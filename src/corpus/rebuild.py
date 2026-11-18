"""Apply frozen source rules to a candidate corpus with complete identity accounting.

Unresolved observations remain quarantined candidates. Layout proposals never
become independent reviews, publication dates, or release-ready observations.
"""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import sys
from difflib import SequenceMatcher

from src.corpus.integrity import (audit_observation, completeness, load_rules,
    region_type, sha256, source_span)
from src.corpus.source_profiles import load_profiles, prepare_span, model_view
from src.run_registry import seal_artifacts


def read_csv(path):
    csv.field_size_limit(sys.maxsize)
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows, fallback):
    fields = sorted(set().union(*(set(r) for r in rows))) if rows else fallback
    with Path(path).open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def title_key(text):
    return re.sub(r'\W+', '', text.casefold())


def linked_variant_record(gid, variant, bodies):
    span=source_span(Path(bodies)/f'pg{gid}.txt',variant['start'],variant['end'])
    for field,value in span.items():
        if field in variant and variant[field]!=value:
            raise ValueError(f'Linked variant source metadata mismatch: {field}')
    record=dict(variant)
    record.update(gutenberg_id=gid,**span,analysis_role='linked_variant_not_independent_work',human_verified=False)
    return record


def compose_crosswalks(earlier, later):
    """Trace original identities through another split/merge without losing history."""
    by_id = {r['legacy_canonical_poem_id']: r for r in later}
    if len(by_id) != len(later):
        raise ValueError('Later crosswalk contains duplicate legacy identities')
    result = []
    for old in earlier:
        previous = old['new_canonical_poem_ids']
        missing = set(previous) - by_id.keys()
        if missing:
            raise ValueError(f'Crosswalk chain has unaccounted identities: {sorted(missing)}')
        targets = sorted({cid for prior in previous for cid in by_id[prior]['new_canonical_poem_ids']})
        result.append(dict(old,
            previous_canonical_poem_ids=previous,
            previous_replacement_occurrence_ids=old['replacement_occurrence_ids'],
            replacement_occurrence_ids=sorted({oid for prior in previous for oid in by_id[prior]['replacement_occurrence_ids']}),
            new_canonical_poem_ids=targets,
            identity_relation='retained' if targets == [old['legacy_canonical_poem_id']] else
                'multi_stage_source_reconciliation' if targets else 'removed_from_candidate_corpus',
            historical_alias_authorized=False))
    return result


def apply_source_metadata(row, work, rule):
    """Apply explicit source metadata without certifying dates or independent review."""
    start, end = int(row['start_line']), int(row['end_line'])
    regions = [r for r in rule.get('metadata_regions', []) if start <= r['end'] and end >= r['start']]
    contained = [r for r in regions if r['start'] <= start and end <= r['end']]
    sources = contained + ([work] if work else [])
    applied = set()
    translation_values = set()
    for evidence in sources:
        if 'authorship_review_required' in evidence:
            value = str(evidence['authorship_review_required']).strip().lower()
            if value not in ('true','false'):
                raise ValueError('Authorship review flag must be true or false')
            row['authorship_review_required'] = value
            applied.add('authorship_review_required')
        for field in ('poet','author_id','country'):
            if field in evidence:
                if field == 'poet' and not str(evidence[field]).strip():
                    raise ValueError('Explicit source poet must be nonblank')
                row[field] = evidence[field]
                applied.add(field)
        if 'is_translation' in evidence:
            value = str(evidence['is_translation']).lower()
            if value not in ('true','false','unknown'):
                raise ValueError('Source translation metadata must be true, false or unknown')
            translation_values.add(value)
            row['is_translation'] = value
            applied.add('is_translation')
        for field in ('translator','original_author','original_language','text_language','translation_evidence','genre','poetic_form','completeness_scope',
                      'originality_status','originality_evidence','authorship_status','authorship_evidence',
                      'collection_authors_json',
                      'is_imitation','adaptation_evidence','parent_title','sequence_id','work_number','printed_number',
                      'source_attribution_basis','attribution_evidence_start','attribution_evidence_end',
                      'attribution_evidence_sha256','authorship_evidence_start','authorship_evidence_end',
                      'authorship_evidence_sha256','source_metadata_addendum_id','identity_mapping_status',
                      'identity_mapping_verified','manifest_author_candidate','collection_author_credit',
                      'completeness_status','external_edition_completeness','html_body_match','html_ending_match',
                      'edition_year_scope','individual_composition_date'):
            if evidence.get(field):
                row[field] = evidence[field]
                applied.add(field)
    if len(translation_values) > 1:
        raise ValueError('Conflicting work and source-region translation evidence')
    if regions and not contained:
        row['is_translation'] = 'unknown'
        row['source_metadata_review_status'] = 'crosses_metadata_region_boundary'
        applied.add('is_translation')
    if (row.get('authorship_review_required') == 'true' and
            str(row.get('poet', '')).strip().lower() == 'unknown' and 'country' not in applied):
        row['country'] = ''
        applied.add('country')
    if applied:
        row['source_metadata_override_fields_json'] = json.dumps(sorted(applied))
    return row


def reconstruction_mapping(source, model):
    """Map long repetitive verse by whole lines without expensive character diffs.

    Changed line blocks are explicitly replacements, never evidence of an exact
    source quote. This intentionally favors conservative offsets over a minimal diff.
    """
    if source == model:
        return [dict(operation='equal',source_start=0,source_end=len(source),model_start=0,model_end=len(model))]
    source_lines, model_lines = source.splitlines(keepends=True), model.splitlines(keepends=True)
    def offsets(lines):
        result = [0]
        for line in lines:
            result.append(result[-1] + len(line))
        return result
    a, b = offsets(source_lines), offsets(model_lines)
    return [dict(operation=tag,source_start=a[i],source_end=a[j],model_start=b[k],model_end=b[l])
            for tag,i,j,k,l in SequenceMatcher(None,source_lines,model_lines).get_opcodes()]


def rebuild_candidates(input_csv, bodies, audit_dir, manifest_csv, out):
    """Reconcile source units; preserve existing IDs only for unchanged observations."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    from src.corpus import integrity, source_profiles
    files = [Path(__file__), Path(integrity.__file__), Path(source_profiles.__file__),
             integrity.RULES, source_profiles.PROFILES]
    snapshots = {path: path.read_bytes() for path in files}
    rows = read_csv(input_csv)
    if len({r['canonical_poem_id'] for r in rows}) != len(rows):
        raise ValueError('Expected one legacy canonical observation per input row')
    manifests = {r['pg_id']: r for r in read_csv(manifest_csv)}
    comparison = {r['canonical_poem_id']: r for r in json.loads(
        (Path(audit_dir) / 'cross_format_evidence.json').read_text())}
    if set(comparison) != {r['canonical_poem_id'] for r in rows}:
        raise ValueError('Frozen audit must cover exactly the input canonical IDs')
    rules, profiles = load_rules(), load_profiles()
    grouped = defaultdict(list)
    for row in rows:
        grouped[row['gutenberg_id']].append(row)
    units = defaultdict(dict)
    for gid, profile in profiles.items():
        if gid in grouped:
            for work in profile['proposed_works']:
                units[gid][work['start'], work['end']] = dict(work)
    for gid, rule in rules.items():
        if gid in grouped:
            for work in rule.get('works', []):
                units[gid].setdefault((work['start'], work['end']), {}).update(work)
    for gid, book_units in units.items():
        ordered = sorted(book_units)
        if any(a[1] >= b[0] for a, b in zip(ordered, ordered[1:])):
            raise ValueError(f'Overlapping replacement source units in PG{gid}')

    candidates, ledger, seeds, variants, gaps = [], [], [], [], []
    frozen_sources = []
    prepared_dir = out/'sources'/'prepared'
    prepared_dir.mkdir(parents=True)
    by_span = {}
    for gid in sorted(grouped, key=int):
        originals = grouped[gid]
        path = Path(bodies) / f'pg{gid}.txt'
        source_bytes = path.read_bytes()
        source_lines = source_bytes.decode('utf-8').splitlines()
        frozen = prepared_dir/path.name
        frozen.write_bytes(source_bytes)
        frozen_sources.append(dict(gutenberg_id=gid,prepared_sha256=sha256(source_bytes),
            original_path=str(path.resolve()),snapshot_path=str(frozen.relative_to(out))))
        for (start, end), work in sorted(units[gid].items()):
            hits = [r for r in originals if int(r['start_line']) <= end and int(r['end_line']) >= start]
            named = [r for r in hits if title_key(r['poem_title']) == title_key(work['title'])]
            donors = named or hits
            authors = {r['poet'] for r in donors if r.get('poet')}
            if len(authors) > 1:
                raise ValueError(f'Ambiguous source-unit author in PG{gid}:{start}-{end}')
            donor = donors[0] if donors else {}
            m = manifests.get(gid, {})
            span = source_span(path, start, end)
            text, transform, profile_id = prepare_span(span['source_text'], gid, start, end, span['prepared_sha256'])
            text = model_view(text, transform)
            unchanged = [r for r in named if int(r['start_line']) == start and int(r['end_line']) == end
                         and r['poem_text'] == text and r.get('prepared_sha256') == span['prepared_sha256']]
            identity = sha256(json.dumps(dict(gid=gid, start=start, end=end, source=span['prepared_sha256'],
                transform=transform, profile=profile_id, model=sha256(text.encode())), sort_keys=True).encode())
            oid = unchanged[0]['occurrence_id'] if len(unchanged) == 1 else f'PG{gid}-{start:06d}-{end:06d}-R{identity[:12]}'
            row = {k: donor.get(k, '') for k in ('poet', 'author_id', 'country', 'source_edition_year', 'genre', 'is_translation', 'source_type', 'book_title')}
            row.update(occurrence_id=oid, gutenberg_id=gid, poem_title=work['title'], poem_text=text,
                poet=next(iter(authors), m.get('author', '')), book_title=m.get('title') or row['book_title'],
                source_profile_id=profile_id, text_transform=transform, model_text_sha256=sha256(text.encode()),
                source_model_mapping_json=json.dumps(reconstruction_mapping(span['source_text'], text)),
                unit_type=work.get('unit_type', 'independent_poem'), genre=row.get('genre') or 'poetry',
                completeness_note=work.get('completeness_note', ''), verification_method='source_rule_reconstruction',
                source_boundary_status=completeness(gid, work['title'], start, end, span['prepared_sha256'])['status'],
                first_publication_year='', date_evidence='', reviewer='', boundary_evidence='',
                legacy_canonical_ids_json=json.dumps(sorted(r['canonical_poem_id'] for r in hits)),
                legacy_date_claims_json=json.dumps(sorted({r.get('first_publication_year', '') for r in hits} - {''})),
                source_comparison_status='SOURCE_CHECKED_BOUNDARY' if completeness(gid, work['title'], start, end, span['prepared_sha256'])['status']=='PASS' else 'SOURCE_LAYOUT_PROPOSAL')
            row.update({k: v for k, v in span.items() if k != 'source_text'})
            row['region_type'] = region_type(gid, start, end, span['prepared_sha256'])
            for flag in ('extraction_verified', 'boundary_verified', 'is_complete', 'date_verified'):
                row[flag] = 'false'
            apply_source_metadata(row, work, rules.get(gid, {}))
            if len(unchanged) == 1:
                seeds.append(dict(occurrence_id=oid, canonical_poem_id=unchanged[0]['canonical_poem_id']))
            candidates.append(row)
            by_span[gid, start, end] = row

        for old in originals:
            start, end = int(old['start_line']), int(old['end_line'])
            span = source_span(path, start, end)
            if span['prepared_sha256'] != old['prepared_sha256']:
                raise ValueError(f'Legacy prepared-source revision changed: {gid}')
            replacements = [by_span[gid, a, b] for a, b in units[gid] if start <= b and end >= a]
            kind = region_type(gid, start, end, span['prepared_sha256'])
            decision = comparison[old['canonical_poem_id']]
            if replacements:
                outcome = 'reconciled_to_source_units'
                # Preserve uncovered source passages, rather than silently deleting
                # material outside the selected units in a merged legacy record.
                covered = [(int(r['start_line']), int(r['end_line'])) for r in replacements]
                uncovered = [n for n in range(start, end+1) if source_lines[n-1].strip()
                    and not any(a <= n <= b for a, b in covered)]
                if uncovered:
                    artifacts = {x['line']: x for x in profiles.get(gid, {}).get('omitted_lines', [])}
                    material = []
                    for n in uncovered:
                        kind_at_line = region_type(gid,n,n,span['prepared_sha256'])
                        if n in artifacts and artifacts[n]['text'] == source_lines[n-1]:
                            kind_at_line = 'profiled_source_artifact'
                        elif gid == '13646' and re.fullmatch(r'\s*\[(?:Illustration|Illustraion)\]\s*', source_lines[n-1], re.I):
                            kind_at_line = 'illustration_marker'
                        material.append(dict(line=n,text=source_lines[n-1],region_type=kind_at_line))
                    gaps.append(dict(legacy_canonical_poem_id=old['canonical_poem_id'], gutenberg_id=gid,
                        source_lines=material,
                        status='REVIEW_REQUIRED' if any(x['region_type'] in ('unknown','mixed','poem_body') for x in material) else 'ACCOUNTED_NON_POEM_MATERIAL',
                        reason='legacy_material_outside_replacement_units'))
            elif kind not in ('unknown', 'poem_body') or decision['status'] in ('EXCLUDED_CONFIRMED_NON_POEM', 'EXCLUDED_TEXTUAL_VARIANT'):
                outcome = 'linked_textual_variant' if kind == 'textual_variant' else 'excluded_typed_source_region'
            else:
                outcome = 'retained_candidate'
                # Drop all old derived features; canonicalization recomputes them.
                allowed = ('occurrence_id', 'gutenberg_id', 'poet', 'author_id', 'country', 'book_title',
                    'poem_title', 'poem_text', 'first_publication_year', 'composition_year', 'source_edition_year',
                    'is_translation', 'translator', 'original_author', 'original_language', 'text_language',
                    'translation_evidence', 'genre', 'source_type', 'unit_type', 'poetic_form', 'sequence_id',
                    'authorship_status', 'authorship_evidence', 'authorship_review_required', 'collection_authors_json',
                    'source_attribution_basis', 'attribution_evidence_start', 'attribution_evidence_end',
                    'attribution_evidence_sha256', 'authorship_evidence_start', 'authorship_evidence_end',
                    'authorship_evidence_sha256', 'source_metadata_addendum_id','identity_mapping_status',
                    'identity_mapping_verified','manifest_author_candidate','collection_author_credit',
                    'completeness_status','external_edition_completeness','html_body_match','html_ending_match',
                    'edition_year_scope','individual_composition_date',
                    'prepared_sha256', 'source_span_sha256', 'source_start_char', 'source_end_char',
                    'start_line', 'end_line', 'model_text_sha256', 'text_transform', 'source_profile_id')
                row = {k: old.get(k, '') for k in allowed}
                row.update(source_comparison_status=decision['status'], source_boundary_status=completeness(
                    gid,row['poem_title'],start,end,span['prepared_sha256'])['status'], region_type=kind,
                    legacy_canonical_ids_json=json.dumps([old['canonical_poem_id']]),
                    source_model_mapping_json=json.dumps(reconstruction_mapping(span['source_text'], old['poem_text'])),
                    verification_method='legacy_reconstruction', reviewer='', boundary_evidence='')
                for flag in ('extraction_verified', 'boundary_verified', 'is_complete', 'date_verified'):
                    row[flag] = 'false'
                apply_source_metadata(row, {}, rules.get(gid, {}))
                candidates.append(row)
                seeds.append(dict(occurrence_id=row['occurrence_id'], canonical_poem_id=old['canonical_poem_id']))
                replacements = [row]
            ledger.append(dict(legacy_canonical_poem_id=old['canonical_poem_id'], legacy_occurrence_id=old['occurrence_id'],
                gutenberg_id=gid, original_title=old['poem_title'], original_start=start, original_end=end,
                original_text_sha256=sha256(old['poem_text'].encode()), outcome=outcome,
                replacement_occurrence_ids=[r['occurrence_id'] for r in replacements], source_region_type=kind,
                old_source_comparison_status=decision['status'], human_verified=False))
        for variant in rules.get(gid, {}).get('variants', []):
            variants.append(linked_variant_record(gid,variant,bodies))
        print(f'Reconciled PG{gid}: {len(originals)} legacy observations', flush=True)
    if len({r['occurrence_id'] for r in candidates}) != len(candidates):
        raise ValueError('Candidate occurrence ID collision')
    audits = [audit_observation(r, Path(bodies)) for r in candidates]
    failures = [a for a in audits if a.get('reconstruction_status') != 'PASS']
    if failures:
        raise ValueError(f'Candidate reconstruction failed: {failures[:3]}')
    write_csv(out/'candidate_occurrences.csv', candidates, ['occurrence_id'])
    write_csv(out/'identity_seed.csv', seeds, ['occurrence_id','canonical_poem_id'])
    for filename, data in [('legacy_reconciliation.json',ledger),('uncovered_source_material.json',gaps),
                           ('linked_textual_variants.json',variants),('source_audit.json',audits),
                           ('source_manifest.json',frozen_sources)]:
        (out/filename).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    # Freeze complete legacy observations, including discarded mixed observations.
    write_csv(out/'legacy_observations.csv',rows,['canonical_poem_id'])
    evidence=out/'evidence';evidence.mkdir()
    hashes={}
    for path,data in snapshots.items():
        if path.read_bytes() != data:
            raise RuntimeError('Rebuild code or source rules changed during reconciliation')
        (evidence/path.name).write_bytes(data);hashes[path.name]=sha256(data)
    for source in frozen_sources:
        if sha256(Path(source['original_path']).read_bytes()) != source['prepared_sha256']:
            raise RuntimeError('Prepared source changed during reconciliation')
    summary=dict(input_observations=len(rows), candidate_occurrences=len(candidates),
        legacy_outcomes=dict(Counter(r['outcome'] for r in ledger)),
        source_comparison_statuses=dict(Counter(r['source_comparison_status'] for r in candidates)),
        source_boundary_statuses=dict(Counter(r['source_boundary_status'] for r in candidates)),
        translation_statuses=dict(Counter(r.get('is_translation','unknown') for r in candidates)),
        source_metadata_overrides=sum(bool(r.get('source_metadata_override_fields_json')) for r in candidates),
        preserved_identity_seeds=len(seeds), new_or_revised_occurrences=len(candidates)-len(seeds),
        legacy_observations_with_uncovered_material=len(gaps), linked_variants=len(variants),
        uncovered_material_statuses=dict(Counter(g['status'] for g in gaps)),
        reconstructed_candidates=len(audits), human_reviews=0, dates_certified=0,
        frozen_prepared_sources=len(frozen_sources),
        input_sha256=sha256(Path(input_csv).read_bytes()), manifest_sha256=sha256(Path(manifest_csv).read_bytes()),
        audit_sha256=sha256((Path(audit_dir)/'cross_format_evidence.json').read_bytes()), evidence_hashes=hashes,
        status='PROVISIONAL_SOURCE_REBUILD', release_ready=False)
    (out/'rebuild_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    seal_artifacts(out)
    return summary
