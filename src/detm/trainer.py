"""Training orchestrator for D-ETM in PyTorch.

Phase 4 & Phase 5:
- Manages GPU/CPU training loop with author-weighted ELBO.
- Gradient clipping and learning rate scheduling.
- Extracts document topic representations theta and dynamic topics beta.
"""

from __future__ import annotations

import logging
import time
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR
from torch.utils.data import DataLoader

from src.detm.dataset import DETMDataset, collate_detm_batch
from src.detm.model import DETM

logger = logging.getLogger(__name__)


class DETMTrainer:
    """Trainer for Dynamic Embedded Topic Model."""

    def __init__(
        self,
        model: DETM,
        lr: float = 1e-3,
        weight_decay: float = 1e-5,
        grad_clip: float = 2.0,
        device: Optional[Union[str, torch.device]] = None,
    ) -> None:
        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        self.model = model.to(self.device)
        self.lr = lr
        self.grad_clip = grad_clip

        self.optimizer = AdamW(
            self.model.parameters(),
            lr=lr,
            weight_decay=weight_decay,
        )

    def fit(
        self,
        dataset: DETMDataset,
        batch_size: int = 128,
        epochs: int = 60,
        log_interval: int = 10,
        shuffle: bool = True,
    ) -> List[Dict[str, float]]:
        """Fit D-ETM model over dataset."""
        dataloader = DataLoader(
            dataset,
            batch_size=batch_size,
            shuffle=shuffle,
            collate_fn=lambda b: collate_detm_batch(b, self.model.vocab_size),
        )
        scheduler = CosineAnnealingLR(self.optimizer, T_max=epochs, eta_min=1e-5)
        num_docs_total = len(dataset)
        history: List[Dict[str, float]] = []

        logger.info(
            "Starting D-ETM training on %s: %d documents, %d epochs, batch_size=%d (K=%d, T=%d, V=%d)...",
            self.device,
            num_docs_total,
            epochs,
            batch_size,
            self.model.num_topics,
            self.model.num_times,
            self.model.vocab_size,
        )
        t_start = time.time()

        for epoch in range(1, epochs + 1):
            self.model.train()
            epoch_loss = 0.0
            epoch_elbo = 0.0
            epoch_recon = 0.0
            epoch_kl = 0.0
            total_batches = len(dataloader)

            for batch in dataloader:
                bow = batch["bow"].to(self.device)
                norm_bow = batch["normalized_bow"].to(self.device)
                timestamps = batch["timestamps"].to(self.device)
                doc_weights = batch["doc_weights"].to(self.device)

                self.optimizer.zero_grad()
                out = self.model(
                    bow=bow,
                    normalized_bow=norm_bow,
                    timestamps=timestamps,
                    doc_weights=doc_weights,
                    num_docs_total=num_docs_total,
                )
                loss = out["loss"]
                loss.backward()

                if self.grad_clip > 0:
                    torch.nn.utils.clip_grad_norm_(self.model.parameters(), self.grad_clip)

                self.optimizer.step()

                epoch_loss += float(loss.item())
                epoch_elbo += float(out["weighted_elbo"].item())
                epoch_recon += float(out["recon_loss"].item())
                epoch_kl += float(out["kl_theta"].item())

            scheduler.step()

            avg_loss = epoch_loss / max(1, total_batches)
            avg_elbo = epoch_elbo / max(1, total_batches)
            avg_recon = epoch_recon / max(1, total_batches)
            avg_kl = epoch_kl / max(1, total_batches)

            record = {
                "epoch": epoch,
                "loss": avg_loss,
                "weighted_elbo": avg_elbo,
                "recon_loss": avg_recon,
                "kl_theta": avg_kl,
                "lr": scheduler.get_last_lr()[0],
            }
            history.append(record)

            if epoch % log_interval == 0 or epoch == 1 or epoch == epochs:
                elapsed = time.time() - t_start
                logger.info(
                    "Epoch [%3d/%3d] (%.1fs) | Loss: %.2f | Weighted ELBO: %.2f | Recon: %.2f | KL: %.2f | LR: %.2e",
                    epoch,
                    epochs,
                    elapsed,
                    avg_loss,
                    avg_elbo,
                    avg_recon,
                    avg_kl,
                    record["lr"],
                )

        logger.info("D-ETM training finished in %.2f seconds.", time.time() - t_start)
        return history

    @torch.no_grad()
    def evaluate_heldout(
        self,
        dataset: DETMDataset,
        batch_size: int = 256,
    ) -> Dict[str, float]:
        """Evaluate held-out validation loss, ELBO, and Perplexity on unseen chunks."""
        self.model.eval()
        dataloader = DataLoader(
            dataset,
            batch_size=batch_size,
            shuffle=False,
            collate_fn=lambda b: collate_detm_batch(b, self.model.vocab_size),
        )
        total_recon = 0.0
        total_kl = 0.0
        total_words = 0.0
        total_docs = len(dataset)

        for batch in dataloader:
            bow = batch["bow"].to(self.device)
            norm_bow = batch["normalized_bow"].to(self.device)
            timestamps = batch["timestamps"].to(self.device)

            mu, logvar = self.model.encode(norm_bow, timestamps)
            theta = torch.softmax(mu, dim=-1)
            beta = self.model.get_beta()
            beta_t = beta[timestamps]
            log_prob_w = torch.log(torch.bmm(theta.unsqueeze(1), beta_t).squeeze(1) + 1e-12)

            nll = - (bow * log_prob_w).sum().item()
            kl = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp()).item()
            words = bow.sum().item()

            total_recon += nll
            total_kl += kl
            total_words += words

        mean_nll = total_recon / max(1.0, total_docs)
        mean_kl = total_kl / max(1.0, total_docs)
        perplexity = float(np.exp(total_recon / max(1.0, total_words)))
        elbo = -(mean_nll + mean_kl)

        return {
            "val_nll_per_doc": round(mean_nll, 2),
            "val_kl_per_doc": round(mean_kl, 2),
            "val_elbo": round(elbo, 2),
            "val_perplexity": round(perplexity, 2),
            "total_val_words": int(total_words),
            "total_val_docs": total_docs,
        }

    @torch.no_grad()
    def infer_topics(
        self,
        dataset: DETMDataset,
        batch_size: int = 256,
    ) -> np.ndarray:
        """Infer document topic distributions theta (shape N x K) for entire dataset."""
        self.model.eval()
        dataloader = DataLoader(
            dataset,
            batch_size=batch_size,
            shuffle=False,
            collate_fn=lambda b: collate_detm_batch(b, self.model.vocab_size),
        )
        thetas: List[np.ndarray] = []

        for batch in dataloader:
            norm_bow = batch["normalized_bow"].to(self.device)
            timestamps = batch["timestamps"].to(self.device)
            mu, _ = self.model.encode(norm_bow, timestamps)
            theta = torch.softmax(mu, dim=-1)
            thetas.append(theta.cpu().numpy())

        return np.vstack(thetas).astype(np.float32)

    @torch.no_grad()
    def get_beta_matrix(self) -> np.ndarray:
        """Get dynamic topic-word distribution tensor beta (shape T x K x V) as numpy array."""
        self.model.eval()
        beta = self.model.get_beta()
        return beta.cpu().numpy().astype(np.float32)

    @torch.no_grad()
    def get_alpha_matrix(self) -> np.ndarray:
        """Get dynamic topic embedding trajectory alpha (shape T x K x L) as numpy array."""
        self.model.eval()
        alpha = self.model.get_alpha()
        return alpha.cpu().numpy().astype(np.float32)
