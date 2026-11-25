"""Dynamic Embedded Topic Model (D-ETM) in PyTorch.

Phase 1 & Phase 5:
- Continuous word embeddings (rho in R^{V x L}) shared with dynamic topic embeddings (alpha_{k,t}).
- Dynamic random-walk topic trajectory: alpha_{k,t} ~ N(alpha_{k,t-1}, delta^2 I).
- Topic-word distributions: beta_{k,t} = softmax(alpha_{k,t} * rho^T).
- Amortized variational inference network for document topic proportions theta_d.
- Author-weighted ELBO training step:
    per_doc_loss = recon_loss + kl_theta
    weighted_elbo = (per_doc_loss * doc_weights).sum() / doc_weights.sum()
    total_loss = weighted_elbo + (alpha_loss / num_docs_total)
"""

from __future__ import annotations

import logging
from typing import Dict, Optional, Tuple, Union

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

logger = logging.getLogger(__name__)


class DETM(nn.Module):
    """Dynamic Embedded Topic Model with Author Loss Weighting."""

    def __init__(
        self,
        num_topics: int = 30,
        num_times: int = 13,
        vocab_size: int = 6000,
        embed_dim: int = 300,
        hidden_dim: int = 800,
        delta: float = 0.005,
        sigma_0: float = 1.0,
        dropout: float = 0.2,
        time_dim: int = 32,
        word_embeddings: Optional[Union[np.ndarray, torch.Tensor]] = None,
        train_embeddings: bool = False,
    ) -> None:
        super().__init__()
        self.num_topics = num_topics
        self.num_times = num_times
        self.vocab_size = vocab_size
        self.embed_dim = embed_dim
        self.hidden_dim = hidden_dim
        self.delta = delta
        self.sigma_0 = sigma_0
        self.time_dim = time_dim

        # ---------------------------------------------------------------------
        # 1. Word Embeddings (rho)
        # ---------------------------------------------------------------------
        self.rho = nn.Parameter(
            torch.empty(vocab_size, embed_dim), requires_grad=train_embeddings
        )
        if word_embeddings is not None:
            if isinstance(word_embeddings, np.ndarray):
                word_embeddings = torch.from_numpy(word_embeddings).float()
            self.rho.data.copy_(word_embeddings)
        else:
            nn.init.normal_(self.rho, std=0.02)

        # ---------------------------------------------------------------------
        # 2. Dynamic Topic Embeddings (alpha_{k,t})
        # Parameterized as alpha_0 + cumsum(delta_alpha_t) for exact continuity
        # ---------------------------------------------------------------------
        self.alpha_0 = nn.Parameter(torch.empty(num_topics, embed_dim))
        nn.init.normal_(self.alpha_0, std=self.sigma_0 * 0.1)

        if num_times > 1:
            self.delta_alpha = nn.Parameter(torch.empty(num_times - 1, num_topics, embed_dim))
            nn.init.normal_(self.delta_alpha, std=self.delta)
        else:
            self.register_parameter("delta_alpha", None)

        # ---------------------------------------------------------------------
        # 3. Variational Inference Network (q(theta | x_d, t_d))
        # ---------------------------------------------------------------------
        self.time_embeddings = nn.Embedding(num_times, time_dim)
        encoder_in_dim = vocab_size + time_dim

        self.encoder = nn.Sequential(
            nn.Linear(encoder_in_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
        )
        self.fc_mu = nn.Linear(hidden_dim, num_topics)
        self.fc_logsigma = nn.Linear(hidden_dim, num_topics)

    def get_alpha(self) -> torch.Tensor:
        """Construct full dynamic topic embedding trajectory alpha of shape (T, K, L)."""
        if self.num_times == 1 or self.delta_alpha is None:
            return self.alpha_0.unsqueeze(0)
        alpha_steps = torch.cat([self.alpha_0.unsqueeze(0), self.delta_alpha], dim=0)
        return torch.cumsum(alpha_steps, dim=0)

    def get_beta(self) -> torch.Tensor:
        """Compute topic-word probability distributions beta of shape (T, K, V)."""
        alpha = self.get_alpha()  # (T, K, L)
        # alpha @ rho.T -> (T, K, V)
        logits = torch.matmul(alpha, self.rho.t())
        return F.softmax(logits, dim=-1)

    def encode(
        self, normalized_bow: torch.Tensor, timestamps: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Encode normalized BoW and timestamps to variational parameters mu and log_sigma2."""
        t_emb = self.time_embeddings(timestamps)  # (B, time_dim)
        enc_in = torch.cat([normalized_bow, t_emb], dim=-1)  # (B, V + time_dim)
        h = self.encoder(enc_in)
        mu = self.fc_mu(h)
        log_sigma2 = torch.clamp(self.fc_logsigma(h), min=-10.0, max=10.0)
        return mu, log_sigma2

    def reparameterize(
        self, mu: torch.Tensor, log_sigma2: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Reparameterization trick: sample gamma ~ N(mu, diag(sigma^2)), theta = softmax(gamma)."""
        if self.training:
            std = torch.exp(0.5 * log_sigma2)
            eps = torch.randn_like(std)
            gamma = mu + eps * std
        else:
            gamma = mu
        theta = F.softmax(gamma, dim=-1)
        return gamma, theta

    def forward(
        self,
        bow: torch.Tensor,
        normalized_bow: torch.Tensor,
        timestamps: torch.Tensor,
        doc_weights: torch.Tensor,
        num_docs_total: int,
    ) -> Dict[str, torch.Tensor]:
        """Forward pass computing author-weighted ELBO and topic dynamics loss."""
        batch_size = bow.size(0)
        mu, log_sigma2 = self.encode(normalized_bow, timestamps)
        gamma, theta = self.reparameterize(mu, log_sigma2)  # theta: (B, K)

        # ---------------------------------------------------------------------
        # Dynamic Topics beta: (T, K, V)
        # Gather beta for documents in current batch: (B, K, V)
        # ---------------------------------------------------------------------
        beta_all = self.get_beta()
        batch_beta = beta_all[timestamps]  # (B, K, V)

        # Word probabilities for each document: P(w | d) = theta_d @ beta_{t_d} -> (B, V)
        # (B, 1, K) @ (B, K, V) -> (B, 1, V) -> (B, V)
        doc_word_prob = torch.bmm(theta.unsqueeze(1), batch_beta).squeeze(1)
        log_doc_word_prob = torch.log(torch.clamp(doc_word_prob, min=1e-12))

        # Reconstruction loss per document: - sum_v (count_v * log P_v)
        recon_loss = -torch.sum(bow * log_doc_word_prob, dim=-1)  # (B,)

        # KL divergence per document: q(gamma | x) || N(0, I)
        kl_theta = -0.5 * torch.sum(1.0 + log_sigma2 - mu.pow(2) - torch.exp(log_sigma2), dim=-1)  # (B,)

        # Author-weighted ELBO per document
        per_doc_loss = recon_loss + kl_theta  # (B,)
        weighted_elbo = torch.sum(per_doc_loss * doc_weights) / (torch.sum(doc_weights) + 1e-8)

        # ---------------------------------------------------------------------
        # Temporal Transition Prior Regularization on alpha
        # ---------------------------------------------------------------------
        alpha_0_penalty = 0.5 * torch.sum(self.alpha_0.pow(2)) / (self.sigma_0**2)
        if self.delta_alpha is not None:
            delta_penalty = 0.5 * torch.sum(self.delta_alpha.pow(2)) / (self.delta**2)
            alpha_loss = alpha_0_penalty + delta_penalty
        else:
            alpha_loss = alpha_0_penalty

        # Total loss scaled by total dataset document count
        total_loss = weighted_elbo + (alpha_loss / max(1, num_docs_total))

        return {
            "loss": total_loss,
            "weighted_elbo": weighted_elbo,
            "recon_loss": torch.mean(recon_loss),
            "kl_theta": torch.mean(kl_theta),
            "alpha_loss": alpha_loss,
            "theta": theta,
        }

    @torch.no_grad()
    def get_topic_top_words(
        self, vocab: Sequence[str], time_idx: int, top_n: int = 15
    ) -> List[List[Tuple[str, float]]]:
        """Extract top N words and probabilities for all topics at time slice time_idx."""
        beta_all = self.get_beta()  # (T, K, V)
        beta_t = beta_all[time_idx].cpu().numpy()  # (K, V)

        topic_words: List[List[Tuple[str, float]]] = []
        for k in range(self.num_topics):
            top_indices = np.argsort(beta_t[k])[::-1][:top_n]
            words = [(vocab[idx], float(beta_t[k, idx])) for idx in top_indices]
            topic_words.append(words)
        return topic_words
