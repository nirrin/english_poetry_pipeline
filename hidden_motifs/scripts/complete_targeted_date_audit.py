#!/usr/bin/env python3
"""Attach a small set of independently sourced date findings to the audit."""
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'hidden_motifs/runs/preflight_001'
path=RUN/'06_readiness/targeted_date_audit.csv'
d=pd.read_csv(path,dtype=str).fillna('')
facts={
 'Tamerlane':{
  'first_publication_year':'1827','corrected_period':'1798–1836','period_change':'No; operational year matches first publication year.',
  'audited_confidence':'High','verified_source_and_evidence':'Edgar Allan Poe Society of Baltimore, Tamerlane and Minor Poems (1827) bibliographic record; poem listed as 1827. https://www.eapoe.org/works/editions/taop.htm',
  'auditor_note':'The poem-level first edition supports operational 1827; the canonical collection fields point to later collected editions (source edition 1900; registry volume year 1911), which must not replace the poem date.'},
 'The Daemon of the World':{
  'composition_year':'1815 (revised from Queen Mab, 1813)','first_publication_year':'1816 (first part); 1839 (second part first printed in the collected edition, per the cited bibliographic account)','corrected_period':'1798–1836 or 1837–1880, depending on whether the corpus text is the 1816 part or a composite full text','period_change':'Potential; verify corpus text version before period assignment.',
  'audited_confidence':'Medium','verified_source_and_evidence':'British Library Ashley MS 4040 catalogue dates the poem manuscript to 1815; historical edition note says Part I appeared with Alastor in 1816 and Part II first appeared in the 1839 volume. https://searcharchives.bl.uk/catalog/040-001979693 ; https://en.wikisource.org/wiki/The_Daemon_of_the_World',
  'auditor_note':'Operational 1816 may date only the first part, while the catalog record labels the whole poem. Inspect exact modeled text/version; a 1839 full-text date would cross the 1837 boundary.'},
 'The Bells':{
  'composition_year':'1848–1849 (draft chronology; exact start disputed)','first_publication_year':'1849','corrected_period':'1837–1880','period_change':'No.',
  'audited_confidence':'High','verified_source_and_evidence':'Edgar Allan Poe Society of Baltimore, poem chronology: manuscript draft in 1849 and publication in Sartain’s Union Magazine (November 1849 issue). https://www.eapoe.org/works/info/pp092.htm',
  'auditor_note':'The 1849 first-publication year is supported. Composition date is less exact than publication date; collected volume dates are later.'},
 'Chillianwallah {1}':{
  'first_publication_year':'1849','corrected_period':'1837–1880','period_change':'No; corrected year remains in the same bin.',
  'audited_confidence':'High','verified_source_and_evidence':'Bibliography of George Meredith records “Chillianwallah” in Chambers’s Edinburgh Journal, July 7, 1849. https://upload.wikimedia.org/wikipedia/commons/b/be/Bibliography_of_the_writings_in_prose_and_verse_of_George_Meredith%2C_O._M_%28IA_bibliographyofwr00esdarich%29.pdf#page=17',
  'auditor_note':'Operational 1851 is two years later than the located first periodical publication; this sample date error does not change the planned broad period.'},
 'Pennsylvania Hall':{
  'composition_year':'1838 (read at the hall dedication, May 15, 1838)','first_publication_year':'Unknown in this audit','corrected_period':'1837–1880','period_change':'No broad-bin change; operational 1837 predates the documented occasion.',
  'audited_confidence':'High for occasion/composition lower bound; publication unknown','verified_source_and_evidence':'Whittier’s collected text states it was read at the dedication of Pennsylvania Hall, Philadelphia, May 15, 1838. https://www.gutenberg.org/cache/epub/9580/pg9580-images.html',
  'auditor_note':'The operational 1837 value cannot be a composition date for this poem; it may describe a collection/source convention. First publication still needs verification.'},
 'Balin and Balan':{
  'first_publication_year':'1885','corrected_period':'1881–1900','period_change':'No.',
  'audited_confidence':'High','verified_source_and_evidence':'The 1885 Tennyson collection Tiresias and Other Poems contains “Balin and Balan”; catalog and poem bibliography record first publication in that volume. https://natlib.govt.nz/records/21749699?search%5Bi%5D%5Bsubject_text%5D=Poems&search%5Bil%5D%5Bcreator%5D=Tennyson%2C%20Alfred%20Tennyson%2C%20Baron%2C%201809-1892.&search%5Bpath%5D=items ; https://poemindex.org/alfred-lord-tennyson/balin-and-balan/',
  'auditor_note':'Operational year agrees with the located first publication.'},
 'Renascence':{
  'composition_year':'1911–1912 (begun 1911; completed/submitted 1912)','first_publication_year':'1912 (The Lyric Year)','corrected_period':'1901–1913','period_change':'No.',
  'audited_confidence':'High','verified_source_and_evidence':'Vassar College Special Collections documents the poem begun in 1911 and accepted in July 1912; Poetry Foundation notes its appearance in The Lyric Year in November 1912. https://www.vassar.edu/specialcollections/docs/Vincent-and-Vassar.pdf#page=11 ; https://www.poetryfoundation.org/poets/edna-st-vincent-millay',
  'auditor_note':'Operational 1912 agrees with first publication; later collected-book publication (1917) is not the poem’s first publication.'},
 'The City In The Sea':{
  'first_publication_year':'1831 as “The Doomed City”; 1845 as “The City in the Sea” in the present revised draft','corrected_period':'1798–1836 (early version) or 1837–1880 (current titled/revised draft)','period_change':'Potential; period assignment depends on matching the corpus text to the historical version.',
  'audited_confidence':'Medium','verified_source_and_evidence':'Poe Society chronology and the collected edition note distinguish the 1831 “Doomed City” from the 1845 present draft under the current title. https://www.eapoe.org/works/info/pp038.htm ; https://www.gutenberg.org/cache/epub/10031/pg10031-images.html',
  'auditor_note':'Operational 1831 is valid for an early version, but may be wrong for the canonical text currently titled “The City in the Sea”. Exact-text/version comparison is needed before historical-bin use.'},
 'The Raven':{
  'first_publication_year':'1845 (New York Evening Mirror, January 29)','corrected_period':'1837–1880','period_change':'No.',
  'audited_confidence':'High','verified_source_and_evidence':'Edgar Allan Poe Society of Baltimore poem chronology records the Evening Mirror first printing on January 29, 1845. https://www.eapoe.org/works/info/pp073.htm',
  'auditor_note':'Operational year agrees with first publication.'},
}
for title,values in facts.items():
 mask=d.poem_title.eq(title)
 for col,val in values.items(): d.loc[mask,col]=val

d.to_csv(path,index=False)
print(f'Updated {sum(d.poem_title.isin(facts))} rows across {len(facts)} independently sourced poem cases; {len(d)} audit rows total.')
