# English Poetry Topic Modeling Results

Integrated poem-level review of the **Two-Tier**, **D-ETM**, and **Soft HDBSCAN** results. The companion CSV has one row for every canonical corpus poem, model assignments and scores, complete Soft HDBSCAN score vectors for all three aggregation methods, and complete D-ETM posterior vectors for poems present in the live D-ETM run.

## Corpus coverage and metadata

- Canonical corpus: 12,123 unique poems across 89 authors.
- CSV author/year coverage: 12,123/12,123 rows have both fields; author and year are taken from the canonical poem catalog.
- Two-Tier assignments: 12,123 poems; 13 macros, 35 submacros, and 59 facets.
- Soft HDBSCAN: 12,123 poems; 59 facet membership scores per poem.
- D-ETM live theta/chunk export: 9,543 poems, 30 topics, 16,258 chunk rows; the remaining 2,580 corpus poems have blank D-ETM score fields.
- D-ETM manifest discrepancy: checked-in manifest reports 8,064 poems, 88 authors, and 13,871 chunks; live theta plus chunk metadata produce 9,543 poems, 89 authors, and 16,258 chunks. CSV D-ETM fields use the live theta/chunk metadata. The manifest needs reconciliation.
- Model/canonical author or year disagreements detected: 0; canonical author/year values are retained in the CSV.

## Score interpretation

- Two-Tier macro/facet scores and probabilities are exported as provided by the Two-Tier assignment file.
- D-ETM values are posterior probabilities from 30 topics. For multi-chunk poems, topic vectors are combined by chunk word-count weighting; each modeled poem’s 30 probabilities sum to 1.
- Soft HDBSCAN outputs are independent cosine affinities in original embedding space to final-facet centroids (clipped to [0, 1]); they are not posterior probabilities and do not sum to one. Stanza/chunk affinities are aggregated by weighted mean, unweighted mean, or max. Top-five normalized within-poem shares are only descriptive shares, not calibrated probabilities. Multi-facet threshold is 0.65 and abstention confidence is 0.55. The pre-export aligned poem audit reports an 86.5% hard/soft top-facet match and 0.6723 median own-facet affinity.

| Soft HDBSCAN aggregation | Poems with multiple facets ≥ 0.65 | Soft-abstained | Ambiguous boundary |
|---|---:|---:|---:|
| weighted_mean | 910 | 6,599 | 10,206 |
| mean | 650 | 7,334 | 10,264 |
| max | 3,798 | 2,190 | 9,841 |

## Two-Tier macro topics

| ID | Macro topic | Poems assigned |
|---:|---|---:|
| M00 | Victorian Nonsense, Limericks & Comic Verse | 762 |
| M01 | Dialect, Oral Ballad & Vernacular Speech | 613 |
| M02 | Classical Myth & Legendary Drama | 677 |
| M03 | Faith, Mortality & Spiritual Reflection | 614 |
| M04 | War, Abolition & American Liberty | 566 |
| M05 | Romantic Love & Domestic Relations | 1,021 |
| M06 | Song, Music & Lament | 762 |
| M07 | Sonnets & Poetic Art | 809 |
| M08 | Flowers, Gardens & Natural Imagery | 852 |
| M09 | Night, Stars & Dream | 577 |
| M10 | Seasons, Weather & Landscape | 1,050 |
| M11 | Birds, Nests & Avian Life | 997 |
| M12 | Sea Voyages & Maritime Life | 1,038 |

### Two-Tier submacro topics

| ID | Parent macro | Submacro topic | Poems |
|---|---|---|---:|
| M1.A | Victorian Nonsense, Limericks & Comic Verse | elenor / maud / murray | 387 |
| M1.B | Victorian Nonsense, Limericks & Comic Verse | romney / leigh / marian | 213 |
| M2.A | Dialect, Oral Ballad & Vernacular Speech | Limericks & Comic Nonsense | 168 |
| M2.B | Dialect, Oral Ballad & Vernacular Speech | Limericks & Comic Nonsense | 66 |
| M3.A | Classical Myth & Legendary Drama | Dialect & Vernacular Speech | 313 |
| M3.B | Classical Myth & Legendary Drama | Dialect & Vernacular Speech | 165 |
| M4.A | Faith, Mortality & Spiritual Reflection | wolf / tap / tree | 265 |
| M4.B | Faith, Mortality & Spiritual Reflection | laura / lizzie / apples | 57 |
| M5.A | War, Abolition & American Liberty | Birds & Avian Song | 286 |
| M6.A | Romantic Love & Domestic Relations | Night, Stars & Dreams | 262 |
| M6.B | Romantic Love & Domestic Relations | moon / eulalie / nights | 77 |
| M6.C | Romantic Love & Domestic Relations | Seasons & Landscape | 675 |
| M6.D | Romantic Love & Domestic Relations | Seasons & Landscape | 139 |
| M6.E | Romantic Love & Domestic Relations | Flowers & Garden Imagery | 785 |
| M6.F | Romantic Love & Domestic Relations | Seasons & Landscape | 240 |
| M7.A | Song, Music & Lament | Sea Voyages & Maritime Life | 494 |
| M8.A | Sonnets & Poetic Art | Classical Myth & Legendary Drama | 194 |
| M8.B | Sonnets & Poetic Art | Classical Myth & Legendary Drama | 342 |
| M8.C | Sonnets & Poetic Art | Faith, Grief & Mortality | 364 |
| M9.A | Flowers, Gardens & Natural Imagery | War & National Liberty | 274 |
| M9.B | Flowers, Gardens & Natural Imagery | War & National Liberty | 84 |
| M9.C | Flowers, Gardens & Natural Imagery | hamilton / burr / money | 338 |
| M9.D | Flowers, Gardens & Natural Imagery | spoon river / lincoln / colt | 80 |
| M10.A | Night, Stars & Dream | Night, Stars & Dreams | 284 |
| M11.A | Seasons, Weather & Landscape | Song & Musical Expression | 573 |
| M11.B | Seasons, Weather & Landscape | bells / christmas / joseph | 50 |
| M11.C | Seasons, Weather & Landscape | Love & Family Relations | 1,166 |
| M11.D | Seasons, Weather & Landscape | Faith, Grief & Mortality | 252 |
| M11.E | Seasons, Weather & Landscape | Love & Family Relations | 124 |
| M11.F | Seasons, Weather & Landscape | Sonnets & Poetic Art | 74 |
| M12.A | Birds, Nests & Avian Life | Faith, Grief & Mortality | 478 |
| M12.B | Birds, Nests & Avian Life | immortality / eternity / heaven | 304 |
| M12.C | Birds, Nests & Avian Life | Faith, Grief & Mortality | 93 |
| M13.A | Sea Voyages & Maritime Life | Love & Family Relations | 619 |
| M13.B | Sea Voyages & Maritime Life | wed / live love / white birds | 53 |

## D-ETM topics

Corpus summaries below are calculated from the live poem-level posterior vectors. “Top-one poems” counts poems where the topic has the highest posterior; “Top-five poems” counts poems where it appears in the five largest posterior values.

| ID | D-ETM topic | Mean posterior | Top-one poems | Top-five poems |
|---|---|---:|---:|---:|
| T01 | T01: Sensory Color & Verdant Nature | 2.9514% | 125 | 1,217 |
| T02 | T02: Chivalric Romance & Verse Saga | 3.9341% | 738 | 1,948 |
| T03 | T03: Domestic Affection, Childhood & Maternal Ties | 4.8396% | 1,141 | 2,775 |
| T04 | T04: Vernacular Portraiture & Antique Vignettes | 2.5597% | 0 | 93 |
| T05 | T05: Maritime Shore & Coastal Solace | 3.1919% | 318 | 1,320 |
| T06 | T06: Mortal Transience, Grave & Somber Horizons | 3.0407% | 116 | 1,228 |
| T07 | T07: Narrative Memory, Song & Pastoral Return | 3.0533% | 245 | 1,541 |
| T08 | T08: Lyrical Atmosphere, Spring Breeze & Music | 2.7711% | 52 | 814 |
| T09 | T09: Dialect, Colloquial Voice & Hearth Vignettes | 2.9288% | 112 | 1,099 |
| T10 | T10: Dynamic Motion, Cyclical Passage & Ascent | 5.9652% | 1,296 | 4,860 |
| T11 | T11: Pastoral Topography, Forest, River & Hills | 3.2427% | 263 | 1,559 |
| T12 | T12: Vocal Release, Flight & Joyful Exultation | 3.9702% | 562 | 1,766 |
| T13 | T13: Human Presence, Kinship, Hands & Eyes | 3.0468% | 281 | 1,367 |
| T14 | T14: Affective Gaze, Smiles, Sighs & Yearning | 3.0221% | 265 | 1,235 |
| T15 | T15: Emotional Inwardness, Heart Sorrow & Hope | 4.1069% | 703 | 2,395 |
| T16 | T16: Celestial Cosmos, Sun, Stars & Floral Dawn | 2.8358% | 68 | 947 |
| T17 | T17: Nocturnal Elegy, Love, Night & Mortality | 4.3857% | 761 | 3,038 |
| T18 | T18: Rupture, Resonant Chimes & Open Thresholds | 3.0722% | 132 | 1,475 |
| T19 | T19: Corporeal Gesture, Stature, Hair & Motion | 2.6628% | 13 | 688 |
| T20 | T20: Mythic Antiquity, Sublime Majesty & Wild Realm | 2.7427% | 53 | 851 |
| T21 | T21: Quiet Resting, Earthly Slumber & Repose | 2.6625% | 88 | 836 |
| T22 | T22: Modern City, Street Realism & Urban Labor | 3.1503% | 164 | 1,618 |
| T23 | T23: Interpersonal Discourse, Speech & Living Voice | 3.7009% | 320 | 2,253 |
| T24 | T24: Martial Valor, Battlefield Flame & Conflict | 2.7810% | 18 | 750 |
| T25 | T25: Moral Dilemma, Conscience, Fear & Shame | 3.5134% | 353 | 1,945 |
| T26 | T26: Imagist Objecthood, Fire, Gold & Texture | 3.3931% | 283 | 1,897 |
| T27 | T27: Intellectual Reflection, Work & Human Mind | 3.5298% | 391 | 2,169 |
| T28 | T28: Glacial Winter, Pale Skies & Bleak Shores | 3.1296% | 235 | 1,518 |
| T29 | T29: Sensual Ferocity, Modernist Pulse & Smoke | 2.8022% | 184 | 1,142 |
| T30 | T30: Transcendental Spirit, Silence & Shadows | 3.0136% | 263 | 1,371 |

## Two-Tier facets and Soft HDBSCAN review

Hard-assigned counts are exclusive Two-Tier facet assignments. Soft support is the number of poems whose weighted-mean affinity for that facet is at least 0.65; a poem may support multiple facets. LLM title wording is reviewed and does not alter poem assignments or scores.

### F00 · Maritime Voyages and Life

- Parent macro: Song, Music & Lament; hard-assigned poems: 426 (4.07% of corpus); weighted-mean soft support ≥ 0.65: 56.
- Top authors among hard assignments: Emily Dickinson (49), Henry Wadsworth Longfellow (38), Rudyard Kipling (33), Walt Whitman (32), Sara Teasdale (31)
- Keywords: sea, ship, sail, ships, sails, shore, tide, seas, boat, port
- Previous label: Sea Voyages & Maritime Life; LLM suggestion: Maritime Voyages and Adventures.
- LLM rationale: Focuses on sea journeys and maritime life.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *If wrecked upon the Shoal of Thought* — Emily Dickinson (1879): If wrecked upon the Shoal of Thought How is it with the Sea? The only Vessel that is shunned Is safe — Sumplicity —
  - *Beat off in our last fight were we?* — Rudyard Kipling (1913): Beat off in our last fight were we? The greater need to seek the sea. For Fortune changeth as the moon To caravel and picaroon. Then Eastward Ho! or Westward Ho! Whichever wind may meetest blow. Our quarry sails on ei…
  - *Not The Pilot* — Walt Whitman (1865): NOT THE PILOT. Not the pilot has charged himself to bring his ship into port, though beaten back and many times baffled; Not the pathfinder penetrating inland weary and long, By deserts parch'd, snows chill'd, rivers…

### F01 · Heterogeneous Motifs

- Parent macro: Victorian Nonsense, Limericks & Comic Verse; hard-assigned poems: 290 (3.19% of corpus); weighted-mean soft support ≥ 0.65: 111.
- Top authors among hard assignments: Emily Dickinson (80), Thomas Hardy (38), Edgar Lee Masters (26), W. B. Yeats (24), Edwin Arlington Robinson (16)
- Keywords: elenor, maud, murray, woman, elenor murray, margery, letters, hair, mary, lady
- Previous label: elenor / maud / murray; LLM suggestion: Heterogeneous Motifs.
- LLM rationale: Keywords and excerpts do not cohere around a single theme.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Nature affects to be sedate* — Emily Dickinson (1870): Nature affects to be sedate Upon occasion, grand But let our observation shut Her practices extend To Necromancy and the Trades Remote to understand Behold our spacious Citizen Unto a Juggler turned -
  - *V.R. 1819–1901 A REVERIE* — Thomas Hardy (1901): V.R. 1819–1901 A REVERIE MOMENTS the mightiest pass uncalendared, And when the Absolute In backward Time outgave the deedful word Whereby all life is stirred: “Let one be born and throned whose mould shall constitute…
  - *NO SECOND TROY* — W. B. Yeats (1910): Why should I blame her that she filled my days With misery, or that she would of late Have taught to ignorant men most violent ways, Or hurled the little streets upon the great, Had they but courage equal to desire? W…

### F02 · African American Vernacular

- Parent macro: Classical Myth & Legendary Drama; hard-assigned poems: 228 (1.36% of corpus); weighted-mean soft support ≥ 0.65: 36.
- Top authors among hard assignments: Paul Laurence Dunbar (127), James Weldon Johnson (17), Amy Lowell (4), Eugene Field (4), Langston Hughes (3)
- Keywords: wen, aint, huh, wid, dis, hit, kin, git, den, roun
- Previous label: Dialect & Vernacular Speech; LLM suggestion: African American Vernacular.
- LLM rationale: Rejected due to rules; revised to 'Dialectical Speech Patterns' focusing on linguistic patterns without geographic or racial specificity.
- Review note: Kept the LLM’s evidence-based label; the facet is dominated by Paul Laurence Dunbar and includes James Weldon Johnson and Langston Hughes.
- Representative poems:
  - *SNOWIN'* — Paul Laurence Dunbar (1899): SNOWIN' Dey is snow upon de meddahs, dey is snow upon de hill, An' de little branch's watahs is all glistenin' an' still; De win' goes roun' de cabin lak a sperrit wan'erin' 'roun'. An' de chillen shakes an' shivahs a…
  - *Nobody's Lookin' But De Owl And De Moon* — James Weldon Johnson (1917): NOBODY'S LOOKIN' BUT DE OWL AND DE MOON (_A Negro Serenade_) De river is a-glistenin' in de moonlight, De owl is set'n high up in de tree; De little stars am twinklin' wid a sof' light, De night seems only jes fu' you…
  - *The Little Old Log Cabin* — Robert W. Service (1907): The Little Old Log Cabin When a man gits on his uppers in a hard-pan sort of town, An' he ain't got nothin' comin' an' he can't afford ter eat, An' he's in a fix for lodgin' an' he wanders up an' down, An' you'd fancy…

### F03 · Comic Limericks

- Parent macro: Dialect, Oral Ballad & Vernacular Speech; hard-assigned poems: 251 (1.39% of corpus); weighted-mean soft support ≥ 0.65: 29.
- Top authors among hard assignments: Edward Lear (160), William Wordsworth & Samuel Taylor Coleridge (1), A. A. Milne (1), Stephen Crane (1), Rudyard Kipling (1)
- Keywords: person, teddy, purchased, nose, conduct, fat, mice, sate, ate, replied
- Previous label: Limericks & Comic Nonsense; LLM suggestion: Comic Limericks and Nonsense.
- LLM rationale: Includes humorous and nonsensical poems.
- Review note: Shortened to distinguish this predominantly limerick facet from the child-oriented nonsense facet.
- Representative poems:
  - *There was an Old Man of Vienna,* — Edward Lear (1888): There was an Old Man of Vienna, Who lived upon Tincture of Senna; When that did not agree, he took Camomile Tea, That nasty Old Man of Vienna.
  - *There was a man with tongue of wood* — Stephen Crane (1899): There was a man with tongue of wood Who essayed to sing, And in truth it was lamentable. But there was one who heard The clip-clapper of this tongue of wood And knew what the man Wished to sing, And with that the sing…
  - *TEDDY BEAR* — A. A. Milne (1924): TEDDY BEAR A bear, however hard he tries, Grows tubby without exercise. Our Teddy Bear is short and fat Which is not to be wondered at; He gets what exercise he can By falling off the ottoman, But generally seems to l…

### F04 · Floral Imagery and Symbolism

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 266 (1.93% of corpus); weighted-mean soft support ≥ 0.65: 138.
- Top authors among hard assignments: Emily Dickinson (48), Christina Rossetti (20), Julia C. R. Dorr (17), Paul Laurence Dunbar (10), Felicia Hemans (10)
- Keywords: roses, rose, sings roses, rose thats, bird sings, red rose, garden, rose white, white garden, flower
- Previous label: Flowers & Garden Imagery; LLM suggestion: Floral Imagery and Symbolism.
- LLM rationale: Highlights poems with flower and garden imagery.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Epitaph* — Edna St. Vincent Millay (1921): EPITAPH Heap not on this mound Roses that she loved so well; Why bewilder her with roses, That she cannot see or smell? She is happy where she lies With the dust upon her eyes.
  - *I have but one rose in the world* — Christina Rossetti (1872): I have but one rose in the world, And my one rose stands a-drooping: Oh, when my single rose is dead There’ll be but thorns for stooping.
  - *A Bouquet* — Henry Timrod (1860): A Bouquet Take first a Cowslip, then an Asphodel, A bridal Rose, some snowy Orange flowers; A Lily next, and by its spotless bell Place the bright Iris, darling of the showers; Set gold Nasturtiums, Elder blooms betwe…

### F05 · Seasonal Cycles

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 270 (1.98% of corpus); weighted-mean soft support ≥ 0.65: 111.
- Top authors among hard assignments: Emily Dickinson (58), Sara Teasdale (21), Christina Rossetti (18), Paul Laurence Dunbar (11), Edna St. Vincent Millay (10)
- Keywords: spring, winter, summer, year, april, autumn, violets, june, snow, seasons
- Previous label: Seasons & Landscape; LLM suggestion: Seasonal Cycles.
- LLM rationale: Excerpts emphasize recurring seasonal patterns and their symbolic meanings.
- Review note: Kept as a concise seasonal label and distinguished from woodland and landscape themes.
- Representative poems:
  - *Spring* — Edna St. Vincent Millay (1921): SPRING To what purpose, April, do you return again? Beauty is not enough. You can no longer quiet me with the redness Of little leaves opening stickily. I know what I know. The sun is hot on my neck as I observe The s…
  - *Wild May* — Claude McKay (1922): WILD MAY Aleta mentions in her tender letters, Among a chain of quaint and touching things, That you are feeble, weighted down with fetters, And given to strange deeds and mutterings. No longer without trace or though…
  - *Did We abolish Frost* — Emily Dickinson (1865): Did We abolish Frost The Summer would not cease — If Seasons perish or prevail Is optional with Us—

### F06 · Avian Life and Nesting

- Parent macro: War, Abolition & American Liberty; hard-assigned poems: 189 (1.85% of corpus); weighted-mean soft support ≥ 0.65: 91.
- Top authors among hard assignments: Emily Dickinson (70), Henry Wadsworth Longfellow (11), Paul Laurence Dunbar (9), Christina Rossetti (9), Felicia Hemans (8)
- Keywords: bird, birds, bells, coo, nest, wings, lark, eagle, graham, robin
- Previous label: Birds & Avian Song; LLM suggestion: Avian Life and Nesting.
- LLM rationale: Focuses on birds, nests, and avian song.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Mama never forgets her birds,* — Emily Dickinson (1860): Mama never forgets her birds, Though in another tree — She looks down just as often And just as tenderly As when her little mortal nest With cunning care she wove — If either of her “sparrows fall,” She “notices,” above.
  - *EARLY IN THE MORNING I HEAR ON YOUR PIANO* — Robert Louis Stevenson (1918): Early in the morning I hear on your piano You (at least, I guess it’s you) proceed to learn to play. Mostly little minds should take and tackle their piano While the birds are singing in the morning of the day.
  - *PREPARATION* — Paul Laurence Dunbar (1896): PREPARATION The little bird sits in the nest and sings A shy, soft song to the morning light; And it flutters a little and prunes its wings. The song is halting and poor and brief, And the fluttering wings scarce stir…

### F07 · Song and Musical Expression

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 228 (2.76% of corpus); weighted-mean soft support ≥ 0.65: 310.
- Top authors among hard assignments: Felicia Hemans (37), Walt Whitman (31), Emily Dickinson (29), Paul Laurence Dunbar (18), Robert Louis Stevenson (13)
- Keywords: pro, vit, music, ans, mon, song, songs, constance, sing, singing
- Previous label: Song & Musical Expression; LLM suggestion: Musical Themes and Lyrics.
- LLM rationale: Highlights musical expression and song.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *We uncommiserate pass into the night* — Robert Louis Stevenson (1896): We uncommiserate pass into the night From the loud banquet, and departing leave A tremor in men’s memories, faint and sweet And frail as music. Features of our face, The tones of the voice, the touch of the loved hand…
  - *Sonnet 14: Are These Wild Thoughts, Thus Fettered in My Rhymes* — Henry Timrod (1860): XIV "Are These Wild Thoughts, Thus Fettered in My Rhymes" Are these wild thoughts, thus fettered in my rhymes, Indeed the product of my heart and brain? How strange that on my ear the rhythmic strain Falls like faint…
  - *Shakspere-Bacon’s Cipher* — Walt Whitman (1855): Shakspere-Bacon’s Cipher I doubt it not--then more, far more; In each old song bequeath’d--in every noble page or text, (Different--something unreck’d before--some unsuspected author,) In every object, mountain, tree,…

### F08 · Woodland and Seasonal Landscapes

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 216 (2.11% of corpus); weighted-mean soft support ≥ 0.65: 113.
- Top authors among hard assignments: Emily Dickinson (19), William Cullen Bryant (15), Henry Wadsworth Longfellow (15), Bliss Carman (14), Robert Louis Stevenson (12)
- Keywords: marmion, clare, green, saint, autumn, summer, palmer, winter, lord, scottish
- Previous label: Seasons & Landscape; LLM suggestion: Natural Tranquility.
- LLM rationale: Excerpts depict serene natural settings like woods and hills, emphasizing calm and peacefulness.
- Review note: Distinguished woodland and weather exemplars from the broader seasonal cycle facet.
- Representative poems:
  - *Dirge In Woods* — George Meredith (1851): DIRGE IN WOODS A wind sways the pines, And below Not a breath of wild air; Still as the mosses that glow On the flooring and over the lines Of the roots here and there. The pine-tree drops its dead; They are quiet, as…
  - *Charles Webster* — Edgar Lee Masters (1916): The pine woods on the hill, And the farmhouse miles away, Showed clear as though behind a lens Under a sky of peacock blue! But a blanket of cloud by afternoon Muffled the earth. And you walked the road And the clover…
  - *After The Winter* — Claude McKay (1922): AFTER THE WINTER Some day, when trees have shed their leaves And against the morning’s white The shivering birds beneath the eaves Have sheltered for the night, We’ll turn our faces southward, love, Toward the summer…

### F09 · Romantic Love and Affection

- Parent macro: Sea Voyages & Maritime Life; hard-assigned poems: 292 (2.10% of corpus); weighted-mean soft support ≥ 0.65: 178.
- Top authors among hard assignments: Ella Wheeler Wilcox (19), Dante Gabriel Rossetti (17), Emily Dickinson (16), Paul Laurence Dunbar (13), Countee Cullen (13)
- Keywords: loves, love, kiss, unfolded, love speak, lover, agnolo, lips, kisses, love loves
- Previous label: Love & Family Relations; LLM suggestion: Romantic Love and Affection.
- LLM rationale: Explores themes of love and intimate relationships.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *LOVE* — Paul Laurence Dunbar (1899): LOVE A life was mine full of the close concern Of many-voiced affairs. The world sped fast; Behind me, ever rolled a pregnant past. A present came equipped with lore to learn. Art, science, letters, in their turn, Eac…
  - *LOVE* — Rupert Brooke (1915): LOVE Love is a breach in the walls, a broken gate, Where that comes in that shall not go again; Love sells the proud heart's citadel to Fate. They have known shame, who love unloved. Even then, When two mouths, thirst…
  - *Sonnet 2: Most Men Know Love But as a Part of Life* — Henry Timrod (1860): II "Most Men Know Love But as a Part of Life" Most men know love but as a part of life; They hide it in some corner of the breast, Even from themselves; and only when they rest In the brief pauses of that daily strife…

### F10 · Grief and Mortality

- Parent macro: Birds, Nests & Avian Life; hard-assigned poems: 185 (2.04% of corpus); weighted-mean soft support ≥ 0.65: 275.
- Top authors among hard assignments: Emily Dickinson (38), Percy Bysshe Shelley (19), Ella Wheeler Wilcox (15), Paul Laurence Dunbar (11), Robert Louis Stevenson (10)
- Keywords: sorrow, grief, pain, end mans, mans desire, goodbye, tears, weep, pity, pleasure
- Previous label: Faith, Grief & Mortality; LLM suggestion: Grief and Mortality.
- LLM rationale: Addresses sorrow, grief, and the human condition.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *For Myself* — Countee Cullen (1925): _For Myself_ What’s in this grave is worth your tear; There’s more than the eye can see; Folly and Pride and Love lie here Buried alive with me.
  - *So glad we are—a Stranger’d deem* — Emily Dickinson (1862): So glad we are—a Stranger’d deem ’T was sorry, that we were— For where the Holiday should be There publishes a Tear — Nor how Ourselves be justified Since Grief and Joy are done So similar — An Optizan Could not decid…
  - *Widow McFarlane* — Edgar Lee Masters (1915): I was the Widow McFarlane, Weaver of carpets for all the village. And I pity you still at the loom of life, You who are singing to the shuttle And lovingly watching the work of your hands, If you reach the day of hate…

### F11 · Immortality and the Afterlife

- Parent macro: Birds, Nests & Avian Life; hard-assigned poems: 228 (1.02% of corpus); weighted-mean soft support ≥ 0.65: 44.
- Top authors among hard assignments: Emily Dickinson (99), Ella Wheeler Wilcox (6), Edgar Lee Masters (4), Walt Whitman (3), Elizabeth Barrett Browning (1)
- Keywords: immortality, eternity, heaven, vitality, death, estimate, isis, paradise, absolute, enable
- Previous label: immortality / eternity / heaven; LLM suggestion: Eternal and Immortal Themes.
- LLM rationale: Explores concepts of immortality and eternity.
- Review note: Clarified the concept as immortality and afterlife.
- Representative poems:
  - *To die— without the Dying* — Emily Dickinson (1865): To die— without the Dying And hve - without the Life This is the hardest Miracle Propounded to Belief.
  - *DEATHLESS.* — Ella Wheeler Wilcox (1888): DEATHLESS. There lies in the center of each man’s heart, A longing and love for the good and pure; And if but an atom, or larger part, I tell you this shall endure--endure After the body has gone to decay-- Yea, after…
  - *A man said to the universe* — Stephen Crane (1899): A man said to the universe: "Sir, I exist!" "However," replied the universe, "The fact has not created in me "A sense of obligation."

### F12 · Divine Comfort and Mortal Suffering

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 274 (2.08% of corpus); weighted-mean soft support ≥ 0.65: 211.
- Top authors among hard assignments: Rudyard Kipling (28), Emily Dickinson (23), Edgar Lee Masters (18), John Greenleaf Whittier (15), Henry Wadsworth Longfellow (13)
- Keywords: lord, christ, god, gods, mercy, prayer, sin, hell, faith, lord god
- Previous label: Faith, Grief & Mortality; LLM suggestion: Divine Comfort and Mortal Suffering.
- LLM rationale: Poems explore faith, divine intervention, and human grief.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Only God — — detect the Sorrow —* — Emily Dickinson (1862): Only God — — detect the Sorrow — Only God- The Jehovahs—are no Babblers — Unto God - God the Son — confide it— Still secure — God the Spirit’s Honor — Just as sure —
  - *Unnamed Sonnet IX* — Edna St. Vincent Millay (1921): IX Let you not say of me when I am old, In pretty worship of my withered hands Forgetting who I am, and how the sands Of such a life as mine run red and gold Even to the ultimate sifting dust, "Behold, Here walketh pa…
  - *The Prayer* — Sara Teasdale (1911): The Prayer My answered prayer came up to me, And in the silence thus spake he: "O you who prayed for me to come, Your greeting is but cold and dumb." My heart made answer: "You are fair, But I have prayed too long to…

### F13 · Achievement and Moral Integrity

- Parent macro: Birds, Nests & Avian Life; hard-assigned poems: 165 (1.48% of corpus); weighted-mean soft support ≥ 0.65: 114.
- Top authors among hard assignments: Emily Dickinson (99), Walt Whitman (12), Ella Wheeler Wilcox (11), Henry Wadsworth Longfellow (6), Rudyard Kipling (5)
- Keywords: announce, drama, paine, camerado, skull, prudence, doubt, provided, gain, pamphlets
- Previous label: announce / drama / paine; LLM suggestion: Achievement and Moral Integrity.
- LLM rationale: Themes of personal accomplishment and ethical living.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Deeds* — Archibald Lampman (1888): DEEDS. 'Tis well with words, oh masters, ye have sought To turn men's yearning to the great and true, Yet first take heed to what your own hands do; By deeds not words the souls of men are taught; Good lives alone are…
  - *Oh what a Grace is this,* — Emily Dickinson (1884): Oh what a Grace is this, What Majesties of Peace, That having breathed The fine—ensuing Right Without Diminuet Proceed!
  - *ACHIEVEMENT.* — Ella Wheeler Wilcox (1888): ACHIEVEMENT. Trust in thine own untried capacity As thou wouldst trust in God Himself. Thy soul Is but an emanation from the whole. Thou dost not dream what forces lie in thee, Vast and unfathomed as the grandest sea.…

### F14 · Dreams and Nightly Reflections

- Parent macro: Night, Stars & Dream; hard-assigned poems: 180 (1.49% of corpus); weighted-mean soft support ≥ 0.65: 104.
- Top authors among hard assignments: Emily Dickinson (25), W. B. Yeats (15), Edgar Lee Masters (13), D. H. Lawrence (9), Paul Laurence Dunbar (8)
- Keywords: dream, dreams, sleep, dreamed, wake, fades dream, awake, dawn, night, room
- Previous label: Night, Stars & Dreams; LLM suggestion: Dreams and Nightly Reflections.
- LLM rationale: Poems focus on dreams, sleep, and nocturnal musings.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *THE DREAM-FOLLOWER* — Thomas Hardy (1901): THE DREAM-FOLLOWER A DREAM of mine flew over the mead To the halls where my old Love reigns; And it drew me on to follow its lead: And I stood at her window-panes; And I saw but a thing of flesh and bone Speeding on t…
  - *WHY FADES A DREAM?* — Paul Laurence Dunbar (1896): WHY FADES A DREAM? Why fades a dream? An iridescent ray Flecked in between the tryst Of night and day. Why fades a dream?-- Of consciousness the shade Wrought out by lack of light and made Upon life's stream. Why fade…
  - *The Suburbs of a Secret* — Emily Dickinson (1873): The Suburbs of a Secret A Strategist should keep, Better than on a Dream intrude To scrutinize the Sleep.

### F15 · Nature, Solitude, and Mortality

- Parent macro: Faith, Mortality & Spiritual Reflection; hard-assigned poems: 132 (1.43% of corpus); weighted-mean soft support ≥ 0.65: 76.
- Top authors among hard assignments: Emily Dickinson (19), Robert Frost (17), Felicia Hemans (14), Edgar Lee Masters (11), Robert Louis Stevenson (7)
- Keywords: tap, tree, wolf, trees, thorn, maple, oak, trunk, woods, gisli
- Previous label: tap / tree / wolf; LLM suggestion: Nature's Solace and Mortality.
- LLM rationale: Imagery of trees and woods reflects on life and death.
- Review note: Retained the model’s nature and mortality interpretation with a more concise title.
- Representative poems:
  - *Samuel Gardner* — Edgar Lee Masters (1915): I who kept the greenhouse, Lover of trees and flowers, Oft in life saw this umbrageous elm, Measuring its generous branches with my eye, And listened to its rejoicing leaves Lovingly patting each other With sweet aeol…
  - *The Wood Road* — Edna St. Vincent Millay (1923): THE WOOD ROAD If I were to walk this way Hand in hand with Grief, I should mark that maple-spray Coming into leaf. I should note how the old burrs Rot upon the ground. Yes, though Grief should know me hers While the w…
  - *THE CHASE* — Paul Laurence Dunbar (1905): THE CHASE The wind told the little leaves to hurry, And chased them down the way, While the mother tree laughed loud in glee, For she thought her babes at play, The cruel wind and the rain laughed loudly, We'll bury t…

### F16 · Regional Dialect and Verse

- Parent macro: Classical Myth & Legendary Drama; hard-assigned poems: 147 (0.92% of corpus); weighted-mean soft support ≥ 0.65: 7.
- Top authors among hard assignments: Rudyard Kipling (48), Robert Louis Stevenson (20), Eugene Field (4), A. E. Housman (3), Paul Laurence Dunbar (3)
- Keywords: ave, sae, frae, bloomin, ome, beind, hae, swat, loot, auld
- Previous label: Dialect & Vernacular Speech; LLM suggestion: Dialectical Narratives.
- LLM rationale: Poems use regional dialects and vernacular speech.
- Review note: Replaced “dialectical,” which can mean argument or reasoning, with a clear regional dialect label.
- Representative poems:
  - *"SOLDIER AN' SAILOR TOO."* — Rudyard Kipling (1896): As I was spittin' into the Ditch aboard o' the Crocodile, I seed a man on a man-o'-war got up in the Reg'lars' style. 'E was scrapin' the paint from off of 'er plates, an' I sez to 'im, "'Oo are you?" Sez 'e, "I'm a J…
  - *TO MESDAMES ZASSETSKY AND GARSCHINE* — Robert Louis Stevenson (1918): The wind may blaw the lee-gang way And aye the lift be mirk an’ gray, An deep the moss and steigh the brae Where a’ maun gang— There’s still an hoor in ilka day For luve and sang. And canty hearts are strangely steele…
  - *The Chances* — Wilfred Owen (1920): The Chances I mind as 'ow the night afore that show Us five got talking,--we was in the know, "Over the top to-morrer; boys, we're for it, First wave we are, first ruddy wave; that's tore it." "Ah well," says Jimmy,--…

### F17 · War and Soldier’s Lament

- Parent macro: Flowers, Gardens & Natural Imagery; hard-assigned poems: 187 (1.06% of corpus); weighted-mean soft support ≥ 0.65: 28.
- Top authors among hard assignments: Walt Whitman (31), Siegfried Sassoon (21), Rudyard Kipling (8), Emily Dickinson (7), Thomas Hardy (6)
- Keywords: soldiers, soldier, boh, brigade, boys home, march, battle, war, cannon, marching
- Previous label: War & National Liberty; LLM suggestion: War and Soldier's Lament.
- LLM rationale: Themes of military conflict and soldiers' experiences.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *I Saw Old General At Bay* — Walt Whitman (1865): I SAW OLD GENERAL AT BAY. I saw old General at bay, (Old as he was, his gray eyes yet shone out in battle like stars,) His small force was now completely hemm'd in, in his works, He call'd for volunteers to run the en…
  - *Lamentations* — Siegfried Sassoon (1918): LAMENTATIONS I found him in the guard-room at the Base. From the blind darkness I had heard his crying And blundered in. With puzzled, patient face A sergeant watched him; it was no good trying To stop it; for he howl…
  - *My friend attacks my friend!* — Emily Dickinson (1859): My friend attacks my friend! Oh Battle picturesque! Then I turn Soldier too, And he turns Satirist! How martial is this place! Had I a mighty gun I think I’d shoot the human race And then to glory run!

### F18 · Animal Imagery and Behavior

- Parent macro: Classical Myth & Legendary Drama; hard-assigned poems: 160 (1.66% of corpus); weighted-mean soft support ≥ 0.65: 6.
- Top authors among hard assignments: Thomas Hood (24), A. A. Milne (15), Edward Lear (14), W. B. Yeats (14), Emily Dickinson (12)
- Keywords: dont, juans, ive, theres, seemd, pretty, slight, ill, hes, present
- Previous label: dont / juans / ive; LLM suggestion: Animal Imagery and Behavior.
- LLM rationale: Focuses on depictions of animal life and interactions.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *The beasts are very wise,* — Rudyard Kipling (1913): The beasts are very wise, Their mouths are clean of lies, They talk one to the other, Bullock to bullock's brother Resting after their labours, Each in stall with his neighbours. But man with goad and whip, Breaks up…
  - *Hop-o’-my-thumb and little Jack Horner* — Christina Rossetti (1872): Hop-o’-my-thumb and little Jack Horner, What do you mean by tearing and fighting? Sturdy dog Trot close round the corner, I never caught him growling and biting.
  - *Those Cattle smalle: than a Bee* — Emily Dickinson (1876): Those Cattle smalle: than a Bee That herd upon the eye — Whose tillage is the passing Crumb — Those Cattle are the Fly — Of Barns for Winter — blameless — Extemporaneous stalls They found to our objection — On eligibl…

### F19 · Nighttime Reflections and Nature

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 270 (1.24% of corpus); weighted-mean soft support ≥ 0.65: 69.
- Top authors among hard assignments: Emily Dickinson (45), Sara Teasdale (22), Bliss Carman (10), Paul Laurence Dunbar (6), Walt Whitman (5)
- Keywords: nokomis, sunset, twilight, hiawatha, narcissus, stars, evening, dusk, tulips, shadows
- Previous label: Night, Stars & Dreams; LLM suggestion: Nighttime Reflections and Nature.
- LLM rationale: Captures the serene and reflective mood of evening and night.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *A SUMMER'S NIGHT* — Paul Laurence Dunbar (1896): A SUMMER'S NIGHT The night is dewy as a maiden's mouth, The skies are bright as are a maiden's eyes, Soft as a maiden's breath the wind that flies Up from the perfumed bosom of the South. Like sentinels, the pines sta…
  - *Rests at Night* — Emily Dickinson (1863): Rests at Night The Sun from shining, Nature—and some Men- Rest at Noon - some Men-— While Nature And the Sun -go on-
  - *The Dark Hills* — Edwin Arlington Robinson (1920): Dark hills at evening in the west, Where sunset hovers like a sound Of golden horns that sang to rest Old bones of warriors under ground, Far now from all the bannered ways Where flash the legions of the sun, You fade…

### F20 · Spiritual and Ethereal Themes

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 171 (2.77% of corpus); weighted-mean soft support ≥ 0.65: 326.
- Top authors among hard assignments: Percy Bysshe Shelley (25), Felicia Hemans (22), Emily Dickinson (19), Walt Whitman (16), Henry Wadsworth Longfellow (16)
- Keywords: faustine, mephistopheles, spirit, heaven, spirits, death, faust, wings, light, thro
- Previous label: faustine / mephistopheles / spirit; LLM suggestion: Spiritual and Ethereal Themes.
- LLM rationale: Involves spiritual and otherworldly elements in poetry.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *As starts the absent dreamer when a train,* — Robert Louis Stevenson (1918): As starts the absent dreamer when a train, Suddenly disengulphed below his feet, Roars forth into the sunlight, to its seat My soul was shaken with immediate pain Intolerable as the scanty breath Of that one word blew…
  - *Spirits Of The Dead* — Edgar Allan Poe (1827): SPIRITS OF THE DEAD [Illustration] Thy soul shall find itself alone ’Mid dark thoughts of the grey tomb-stone— Not one, of all the crowd, to pry Into thine hour of secrecy. Be silent in that solitude Which is not lone…
  - *THE RABBI'S SONG* — Rudyard Kipling (1913): If Thought can reach to Heaven, On Heaven let it dwell, For fear thy Thought be given Like power to reach to Hell. For fear the desolation And darkness of thy mind Perplex an habitation Which thou hast left behind. Le…

### F21 · Children’s Nonsense and Play

- Parent macro: Dialect, Oral Ballad & Vernacular Speech; hard-assigned poems: 151 (0.54% of corpus); weighted-mean soft support ≥ 0.65: 5.
- Top authors among hard assignments: Edward Lear (65), A. A. Milne (1)
- Keywords: papa, papas, leonard, ernest, nice, kite, jam, inkstand, cook, zebra
- Previous label: Limericks & Comic Nonsense; LLM suggestion: Limericks and Comic Nonsense.
- LLM rationale: Includes playful and humorous short poems.
- Review note: Renamed from limericks to children’s nonsense and play based on the exemplar poems.
- Representative poems:
  - *B was once a little bear,* — Edward Lear (1888): B was once a little bear, Beary, Wary, Hairy, Beary, Taky cary, Little bear!
  - *THE FOUR FRIENDS* — A. A. Milne (1924): THE FOUR FRIENDS Ernest was an elephant, a great big fellow, Leonard was a lion with a six-foot tail, George was a goat, and his beard was yellow, And James was a very small snail. Leonard had a stall, and a great big…

### F22 · Sonnets and Poetic Form

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 79 (0.61% of corpus); weighted-mean soft support ≥ 0.65: 107.
- Top authors among hard assignments: Felicia Hemans (13), Alice Meynell (13), Percy Bysshe Shelley (11), Thomas Hood (11), William Cullen Bryant (4)
- Keywords: sonnet, dante, sonnets, guido, rafaels, poets, meanings, que, amor, inferno
- Previous label: Sonnets & Poetic Art; LLM suggestion: Sonnets and Poetic Form.
- LLM rationale: Focuses on the structure and themes of sonnets.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Prefatory Sonnet* — William Wordsworth (1807): PREFATORY SONNET. * * * * * Nuns fret not at their Convent's narrow room; And Hermits are contented with their Cells; And Students with their pensive Citadels: Maids at the Wheel, the Weaver at his Loom, Sit blithe an…
  - *Introductory Sonnet* — Dante Gabriel Rossetti (1881): INTRODUCTORY SONNET A Sonnet is a moment's monument,-- Memorial from the Soul's eternity To one dead deathless hour. Look that it be, Whether for lustral rite or dire portent, Of its own arduous fulness reverent: Carv…
  - *Sonnet To Liberty* — Oscar Wilde (1881): SONNET TO LIBERTY NOT that I love thy children, whose dull eyes See nothing save their own unlovely woe, Whose minds know nothing, nothing care to know,— But that the roar of thy Democracies, Thy reigns of Terror, thy…

### F23 · Romantic Love and Reunion

- Parent macro: Sea Voyages & Maritime Life; hard-assigned poems: 278 (1.08% of corpus); weighted-mean soft support ≥ 0.65: 108.
- Top authors among hard assignments: Sara Teasdale (60), Dorothy Parker (7), Edna St. Vincent Millay (6), Paul Laurence Dunbar (5), Emily Dickinson (5)
- Keywords: love, white love, love calling, penny, song love, song, loved, lost light, grass stars, stone feet
- Previous label: love / penny / song; LLM suggestion: Yearning and Absence.
- LLM rationale: Excerpts express longing for absent loved ones and the impact of their return.
- Review note: Distinguished romantic return and reunion from the separate parting and separation facet.
- Representative poems:
  - *LINES* — Thomas Hood (1825): LINES. Let us make a leap, my dear, In our love, of many a year, And date it very far away, On a bright clear summer day, When the heart was like a sun To itself, and falsehood none; And the rosy lips a part Of the ve…
  - *The Return* — Sara Teasdale (1920): The Return He has come, he is here, My love has come home, The minutes are lighter Than flying foam, The hours are like dancers On gold-slippered feet, The days are young runners Naked and fleet-- For my love has retu…
  - *For an Unknown Lady* — Dorothy Parker (1926): _For an Unknown Lady_ Lady, if you'd slumber sound, Keep your eyes upon the ground. If you'd toss and turn at night, Slip your glances left and right. Would the mornings find you gay, Never give your heart away. Would…

### F24 · Memory and Time’s Passage

- Parent macro: Birds, Nests & Avian Life; hard-assigned poems: 121 (1.91% of corpus); weighted-mean soft support ≥ 0.65: 296.
- Top authors among hard assignments: Emily Dickinson (43), Edgar Lee Masters (17), Ella Wheeler Wilcox (15), Paul Laurence Dunbar (12), Henry Wadsworth Longfellow (11)
- Keywords: years, bishop, jaffa, past, youth, montreaux, lifes, hours, age, memory
- Previous label: years / bishop / jaffa; LLM suggestion: Memories of Youth and Age.
- LLM rationale: Poems reflect on past times and the passage of life.
- Review note: Shortened the model suggestion while preserving its memory and aging focus.
- Representative poems:
  - *Too happy Time dissolves itself* — Emily Dickinson (1870): Too happy Time dissolves itself And leaves no remnant by — ’Tis Anguish not a Feather hath Or too much weight to fly—
  - *DE M. ANTONIO* — Robert Louis Stevenson (1918): Now Antoninus, in a smiling age, Counts of his life the fifteenth finished stage. The rounded days and the safe years he sees, Nor fears death’s water mounting round his knees. To him remembering not one day is sad, N…
  - *James Garber* — Edgar Lee Masters (1915): Do you remember, passer-by, the path I wore across the lot where now stands the opera house Hasting with swift feet to work through many years? Take its meaning to heart: You too may walk, after the hills at Miller’s…

### F25 · Law, Power, and Public Judgment

- Parent macro: Flowers, Gardens & Natural Imagery; hard-assigned poems: 167 (0.66% of corpus); weighted-mean soft support ≥ 0.65: 17.
- Top authors among hard assignments: Edgar Lee Masters (72), Emily Dickinson (3), Walt Whitman (1), Oscar Wilde (1), Percy Bysshe Shelley (1)
- Keywords: spoon river, spoon, lincoln, colt, elenor, county, elenor murray, burtons, murray, courthouse
- Previous label: spoon river / lincoln / colt; LLM suggestion: Legal and Civic Reflections.
- LLM rationale: Excerpts focus on legal figures and civic institutions, reflecting on their legacy and societal impact.
- Review note: Removed the named Spoon River reference and generalized toward legal and civic evidence.
- Representative poems:
  - *Judge Somers* — Edgar Lee Masters (1915): How does it happen, tell me, That I who was most erudite of lawyers, Who knew Blackstone and Coke Almost by heart, who made the greatest speech The court-house ever heard, and wrote A brief that won the praise of Just…
  - *I Hear It Was Charged Against Me* — Walt Whitman (1855): I Hear It Was Charged Against Me I hear it was charged against me that I sought to destroy institutions, But really I am neither for nor against institutions, (What indeed have I in common with them? or what with the…
  - *A Dead Statesman* — Rudyard Kipling (1919): I could not dig; I dared not rob: Therefore I lied to please the mob. Now all my lies are proved untrue, And I must face the men I slew. What tale shall save me here among Mine angry and defrauded young?

### F26 · Domestic and Romantic Scenes

- Parent macro: Victorian Nonsense, Limericks & Comic Verse; hard-assigned poems: 168 (1.76% of corpus); weighted-mean soft support ≥ 0.65: 39.
- Top authors among hard assignments: Thomas Hood (19), Thomas Hardy (14), John Greenleaf Whittier (14), Christina Rossetti (11), George Meredith (9)
- Keywords: romney, leigh, marian, aurora, kate, cousin, lady, wife, katie, woman
- Previous label: romney / leigh / marian; LLM suggestion: Domestic and Romantic Scenes.
- LLM rationale: Poems describe family and romantic relationships.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *CURTAIN* — Paul Laurence Dunbar (1896): CURTAIN Villain shows his indiscretion, Villain's partner makes confession. Juvenile, with golden tresses, Finds her pa and dons long dresses. Scapegrace comes home money-laden, Hero comforts tearful maiden, Soubrette…
  - *Love and a Question* — Robert Frost (1913): Love and a Question A STRANGER came to the door at eve, And he spoke the bridegroom fair. He bore a green-white stick in his hand, And, for all burden, care. He asked with the eyes more than the lips For a shelter for…
  - *SHOES AND STOCKINGS* — A. A. Milne (1924): SHOES AND STOCKINGS There’s a cavern in the mountain where the old men meet (_Hammer, hammer, hammer . . . Hammer, hammer, hammer_ . . .) They make gold slippers for my lady’s feet (_Hammer, hammer, hammer . . . Hamme…

### F27 · Love and Loss

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 227 (1.16% of corpus); weighted-mean soft support ≥ 0.65: 313.
- Top authors among hard assignments: Emily Dickinson (29), Elizabeth Barrett Browning (13), Percy Bysshe Shelley (11), Charlotte, Emily & Anne Brontë (8), Christina Rossetti (8)
- Keywords: theei, weep, tim, lips, knowest, love, jesus, loves, hast, pain
- Previous label: Love & Family Relations; LLM suggestion: Love and Loss.
- LLM rationale: Themes of love and grief are central in the excerpts.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *23* — Elizabeth Barrett Browning (1850): XXIII Is it indeed so? If I lay here dead, Wouldst thou miss any life in losing mine? And would the sun for thee more coldly shine Because of grave-damps falling round my head? I marvelled, my Belovëd, when I read Thy…
  - *TO MARY SHELLEY* — Percy Bysshe Shelley (1810): TO MARY SHELLEY. My dearest Mary, wherefore hast thou gone, And left me in this dreary world alone? Thy form is here indeed—a lovely one— But thou art fled, gone down the dreary road, That leads to Sorrow’s most obscu…
  - *Thou Reader* — Walt Whitman (1855): Thou Reader Thou reader throbbest life and pride and love the same as I, Therefore for thee the following chants.

### F28 · Heat and Light Imagery

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 135 (1.37% of corpus); weighted-mean soft support ≥ 0.65: 97.
- Top authors among hard assignments: Emily Dickinson (17), Amy Lowell (10), Sara Teasdale (9), Robert Frost (9), Henry Wadsworth Longfellow (9)
- Keywords: osseo, red heat, white heat, heat, boom, clang, moon, chimney, merlin, lamp
- Previous label: osseo / red heat / boom; LLM suggestion: Heat and Light Imagery.
- LLM rationale: Poems use heat and light as central motifs.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *We met as Sparks — Diverging Flints* — Emily Dickinson (1864): We met as Sparks — Diverging Flints Sent various — scattered ways — We parted as the Central Flint Were cloven with an Adze- Subsisting on the Light We bore Before We felt the Dark— A Flint unto this Day - perhaps — B…
  - *Light* — Lola Ridge (1918): Light... (Breaking mists... Hills gliding like hands out of a slipping hold...) Light over the pit mouths, Streaming in tenuous rays down the black gullets of the Hill... (The copper, insensate, sleeping in the buried…
  - *August Moonrise* — Sara Teasdale (1920): August Moonrise The sun was gone, and the moon was coming Over the blue Connecticut hills; The west was rosy, the east was flushed, And over my head the swallows rushed This way and that, with changeful wills. I heard…

### F29 · Faith and Mortality

- Parent macro: Sonnets & Poetic Art; hard-assigned poems: 127 (3.00% of corpus); weighted-mean soft support ≥ 0.65: 137.
- Top authors among hard assignments: Edgar Lee Masters (36), Thomas Hardy (34), Edwin Arlington Robinson (33), Emily Dickinson (32), Henry Wadsworth Longfellow (20)
- Keywords: dead, peter, read, elenor, devil, truth, killigrew, grave, room, years
- Previous label: Faith, Grief & Mortality; LLM suggestion: Faith and Mortality.
- LLM rationale: Excerpts explore themes of death and spiritual reflection.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *A CAMEO* — Algernon Charles Swinburne (1866): A CAMEO There was a graven image of Desire Painted with red blood on a ground of gold Passing between the young men and the old, And by him Pain, whose body shone like fire, And Pleasure with gaunt hands that grasped…
  - *Zilpha Marsh* — Edgar Lee Masters (1915): At four o’clock in late October I sat alone in the country school-house Back from the road, mid stricken fields, And an eddy of wind blew leaves on the pane, And crooned in the flue of the cannon-stove, With its open…
  - *I went to Heaven —* — Emily Dickinson (1862): I went to Heaven — ’Twas a small Town — Lit— with a Ruby - Lathed- with Down- Stiller — than the fields At the full Dew - Beautiful —as Pictures — No Man drew. People —like the Moth - Of Mechlin — frames — Duties — of…

### F30 · Epic Sagas and Heroic Legends

- Parent macro: Sonnets & Poetic Art; hard-assigned poems: 164 (1.77% of corpus); weighted-mean soft support ≥ 0.65: 67.
- Top authors among hard assignments: Felicia Hemans (62), Henry Wadsworth Longfellow (51), Thomas Hardy (11), Rudyard Kipling (9), Percy Bysshe Shelley (6)
- Keywords: sigurd, brynhild, king, kings, gudrun, sword, hall, nought, deeds, folk
- Previous label: Classical Myth & Legendary Drama; LLM suggestion: Classical Legends and Myths.
- LLM rationale: Includes references to classical figures and themes.
- Review note: Replaced a generic classical-myth label with the epic-saga evidence in the keywords.
- Representative poems:
  - *OZYMANDIAS* — Percy Bysshe Shelley (1818): OZYMANDIAS. I met a traveller from an antique land Who said: Two vast and trunkless legs of stone Stand in the desert...Near them, on the sand, Half sunk, a shattered visage lies, whose frown, And wrinkled lip, and sn…
  - *THE PEASANT GIRL OF THE RHONE.* — Felicia Hemans (1808): THE PEASANT GIRL OF THE RHONE. ----“There is but one place in the world-- Thither, where he lies buried! ... There, there is all that still remains of him: That single spot is the whole earth to me.” Coleridge’s “Wall…
  - *Tales of a Wayside Inn: Part Second, Prelude* — Henry Wadsworth Longfellow (1872): A cold, uninterrupted rain, That washed each southern window-pane, And made a river of the road; A sea of mist that overflowed The house, the barns, the gilded vane, And drowned the upland and the plain, Through which…

### F31 · Abolition and Liberty

- Parent macro: Flowers, Gardens & Natural Imagery; hard-assigned poems: 152 (0.69% of corpus); weighted-mean soft support ≥ 0.65: 2.
- Top authors among hard assignments: John Greenleaf Whittier (46), Walt Whitman (11), Edgar Lee Masters (9), William Wordsworth (2), William Cullen Bryant (2)
- Keywords: freedoms, freedom, slavery, carolina, slave, massachusetts, pennsylvania, liberty, free, flag
- Previous label: War & National Liberty; LLM suggestion: Abolition and Liberty.
- LLM rationale: Focuses on themes of freedom and the abolition of slavery.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *The Three Monuments* — W. B. Yeats (1927): They hold their public meetings where Our most renowned patriots stand, One among the birds of the air, A stumpier on either hand; And all the popular statesmen say That purity built up the state And after kept it fro…
  - *Sersmith the Dentist* — Edgar Lee Masters (1916): Do you think that odes and sermons, And the ringing of church bells, And the blood of old men and young men, Martyred for the truth they saw With eyes made bright by faith in God, Accomplished the world’s great reform…
  - *The Pine-Tree* — John Greenleaf Whittier (1840): THE PINE-TREE. Written on hearing that the Anti-Slavery Resolves of Stephen C. Phillips had been rejected by the Whig Convention in Faneuil Hall, in 1846. LIFT again the stately emblem on the Bay State's rusted shield…

### F32 · Labor and Social Struggles

- Parent macro: Flowers, Gardens & Natural Imagery; hard-assigned poems: 127 (1.25% of corpus); weighted-mean soft support ≥ 0.65: 68.
- Top authors among hard assignments: Rudyard Kipling (27), Emily Dickinson (13), Edgar Lee Masters (10), Paul Laurence Dunbar (8), W. B. Yeats (8)
- Keywords: hamilton, burr, money, wage, hogs, work, clergyman, hunger, lubin, labour
- Previous label: hamilton / burr / money; LLM suggestion: Labor and Social Struggles.
- LLM rationale: Highlights themes of labor, social inequality, and struggle.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Enslaved* — Claude McKay (1922): ENSLAVED Oh when I think of my long-suffering race, For weary centuries despised, oppressed, Enslaved and lynched, denied a human place In the great life line of the Christian West; And in the Black Land disinherited,…
  - *The Discipline Of Wisdom* — George Meredith (1851): THE DISCIPLINE OF WISDOM RICH labour is the struggle to be wise, While we make sure the struggle cannot cease. Else better were it in some bower of peace Slothful to swing, contending with the flies. You point at Wisd…
  - *All men for Honor hardest work* — Emily Dickinson (1871): All men for Honor hardest work But are not known to earn — Paid after they have ceased to work In Infamy or Urn-

### F33 · National Song and Landscape

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 172 (1.97% of corpus); weighted-mean soft support ≥ 0.65: 199.
- Top authors among hard assignments: Walt Whitman (49), Felicia Hemans (34), Robert Louis Stevenson (22), Paul Laurence Dunbar (9), Emily Dickinson (8)
- Keywords: pioneers, pennant, songs, states, land, sing, america, song, wind, lands
- Previous label: Song & Musical Expression; LLM suggestion: Nature's Melodic Voice.
- LLM rationale: Excerpts emphasize singing and natural elements like wind and land, reflecting a poetic mode of expressing nature through song.
- Review note: Removed country-specific phrasing and retained the national song and landscape theme.
- Representative poems:
  - *From Paumanok Starting I Fly Like A Bird* — Walt Whitman (1865): FROM PAUMANOK STARTING I FLY LIKE A BIRD From Paumanok starting I fly like a bird, Around and around to soar to sing the idea of all, To the north betaking myself to sing there arctic songs, To Kanada till I absorb Ka…
  - *WHAT being in rank-old nature should earlier have that breath been* — Gerard Manley Hopkins (1918): _53_ WHAT being in rank-old nature should earlier have that breath been That here personal tells off these heart-song powerful peals?-- A bush-browed, beetle-browed billow is it? With a south-westerly wind blustering,…
  - *COME, MY BELOVED, HEAR FROM ME* — Robert Louis Stevenson (1918): Come, my beloved, hear from me Tales of the woods or open sea. Let our aspiring fancy rise A wren’s flight higher toward the skies; Or far from cities, brown and bare, Play at the least in open air. In all the tales m…

### F34 · Fruit and Temptation

- Parent macro: Faith, Mortality & Spiritual Reflection; hard-assigned poems: 133 (0.47% of corpus); weighted-mean soft support ≥ 0.65: 5.
- Top authors among hard assignments: Emily Dickinson (8), H. D. (Hilda Doolittle) (6), Amy Lowell (6), Robert Frost (5), Christina Rossetti (4)
- Keywords: laura, lizzie, apples, fruit, peach, goblin, apple, grapes, buy, fruits
- Previous label: laura / lizzie / apples; LLM suggestion: Fruit and Temptation.
- LLM rationale: Involves fruit and themes of temptation and allure.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *THE UNLUCKY APPLE* — Paul Laurence Dunbar (1905): THE UNLUCKY APPLE 'Twas the apple that in Eden Caused our father's primal fall; And the Trojan War, remember-- 'Twas an apple caused it all. So for weeks I've hesitated, You can guess the reason why, For I want to tel…
  - *THE COW IN APPLE TIME* — Robert Frost (1916): THE COW IN APPLE TIME Something inspires the only cow of late To make no more of a wall than an open gate, And think no more of wall-builders than fools. Her face is flecked with pomace and she drools A cider syrup. H…
  - *Currants on a bush* — Christina Rossetti (1872): Currants on a bush, And figs upon a stem, And cherries on a bending bough, And Ned to gather them.

### F35 · Hope, Suffering, and Consolation

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 132 (1.72% of corpus); weighted-mean soft support ≥ 0.65: 458.
- Top authors among hard assignments: Felicia Hemans (43), Percy Bysshe Shelley (13), Dante Gabriel Rossetti (11), Charlotte, Emily & Anne Brontë (9), Julia C. R. Dorr (9)
- Keywords: lady pain, sate, calm, hope, human, hopes, heaven, tears, pain, fear
- Previous label: lady pain / sate / calm; LLM suggestion: Emotional Reflections.
- LLM rationale: Explores themes of pain, hope, and emotional states.
- Review note: Replaced the vague emotional label with the hope, suffering, and consolation evidence.
- Representative poems:
  - *TO-MORROW* — Percy Bysshe Shelley (1810): TO-MORROW. Where art thou, beloved To-morrow? When young and old, and strong and weak, Rich and poor, through joy and sorrow, Thy sweet smiles we ever seek,— In thy place—ah! well-a-day! We find the thing we fled—To-day.
  - *NECESSITY.* — Ella Wheeler Wilcox (1888): NECESSITY. Necessity, whom long I deemed my foe, Thou cold, unsmiling, and hard-visaged dame, Now I no longer see thy face, I know Thou wert my friend beyond reproach or blame. My best achievements and the fairest fli…
  - *THE FOUNT OF TEARS* — Paul Laurence Dunbar (1903): THE FOUNT OF TEARS All hot and grimy from the road, Dust gray from arduous years, I sat me down and eased my load Beside the Fount of Tears. The waters sparkled to my eye, Calm, crystal-like, and cool, And breathing t…

### F36 · Grief and Despair

- Parent macro: Birds, Nests & Avian Life; hard-assigned poems: 162 (0.77% of corpus); weighted-mean soft support ≥ 0.65: 55.
- Top authors among hard assignments: Emily Dickinson (58), Walt Whitman (5), Thomas Hardy (3), Percy Bysshe Shelley (3), Countee Cullen (3)
- Keywords: grave, surely die, hope dead, dreamd, die, dead, prospective, consciousness, dead past, living dying
- Previous label: Faith, Grief & Mortality; LLM suggestion: Grief and Despair.
- LLM rationale: Poems focus on themes of death, loss, and hopelessness.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *FRAGMENT: DEATH IN LIFE* — Percy Bysshe Shelley (1810): FRAGMENT: DEATH IN LIFE. My head is heavy, my limbs are weary, And it is not life that makes me move.
  - *More than the Grave is closed to me —* — Emily Dickinson (1880): More than the Grave is closed to me — The Grave and that Eternity To which the Grave adheres — I cling to nowhere till I fall - The Crash of nothing, yet of all - How similar appears —
  - *Benjamin Pantier* — Edgar Lee Masters (1915): Together in this grave lie Benjamin Pantier, attorney at law, And Nig, his dog, constant companion, solace and friend. Down the gray road, friends, children, men and women, Passing one by one out of life, left me till…

### F37 · Family and Childhood

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 145 (1.02% of corpus); weighted-mean soft support ≥ 0.65: 124.
- Top authors among hard assignments: Edgar Lee Masters (9), Frances Ellen Watkins Harper (7), Felicia Hemans (7), Julia C. R. Dorr (7), Robert Louis Stevenson (7)
- Keywords: child, mother, boy, baby, father, babe, mothers, judas, son, christian statesman
- Previous label: Love & Family Relations; LLM suggestion: Family and Childhood.
- LLM rationale: Themes revolve around familial relationships and childhood memories.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *45* — Stephen Crane (1895): XLV Tradition, thou art for suckling children, Thou art the enlivening milk for babes; But no meat for men is in thee. Then-- But, alas, we all are babes.
  - *Who were “the Father and the Son”* — Emily Dickinson (1873): Who were “the Father and the Son” We pondered when a child, And what had they to do with us And when portentous told With inference appalling By Childhood fortified We thought, at least they are no worse Than they hav…
  - *The Forsaken* — Amy Lowell (1914): The Forsaken Holy Mother of God, Merciful Mary. Hear me! I am very weary. I have come from a village miles away, all day I have been coming, and I ache for such far roaming. I cannot walk as light as I used, and my th…

### F38 · Spring and Sorrow

- Parent macro: Sea Voyages & Maritime Life; hard-assigned poems: 93 (1.92% of corpus); weighted-mean soft support ≥ 0.65: 338,102.
- Top authors among hard assignments: Sara Teasdale (31), Paul Laurence Dunbar (16), Bliss Carman (14), D. H. Lawrence (13), Emily Dickinson (11)
- Keywords: april, june, pain, beauty, john keats, dreams, year thats, aroving, kiss, spring
- Previous label: april / june / pain; LLM suggestion: Spring and Sorrow.
- LLM rationale: Imagery of spring and dreams intertwined with pain and longing.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *MAID QUIET* — W. B. Yeats (1899): Where has Maid Quiet gone to, Nodding her russet hood? The winds that awakened the stars Are blowing through my blood. O how could I be so calm When she rose up to depart? Now words that called up the lightning Are hu…
  - *Troubled Woman* — Langston Hughes (1926): TROUBLED WOMAN She stands In the quiet darkness, This troubled woman, Bowed by Weariness and pain, Like an Autumn flower In the frozen rain. Like a Wind-blown autumn flower That never lifts its head Again.
  - *DREAMS* — Paul Laurence Dunbar (1899): DREAMS What dreams we have and how they fly Like rosy clouds across the sky; Of wealth, of fame, of sure success, Of love that comes to cheer and bless; And how they wither, how they fade, The waning wealth, the jilti…

### F39 · Wealth and Poverty

- Parent macro: Flowers, Gardens & Natural Imagery; hard-assigned poems: 182 (0.50% of corpus); weighted-mean soft support ≥ 0.65: 7.
- Top authors among hard assignments: Emily Dickinson (38), Sara Teasdale (4), Walt Whitman (3), Ezra Pound (2), Robert W. Service (2)
- Keywords: poverty, riches, valentines, oneandtwenty, advised, cent, price, debt, superseded, lower higher
- Previous label: poverty / riches / valentines; LLM suggestion: Wealth and Poverty.
- LLM rationale: Poems explore contrasts between wealth and poverty, often through personal anecdotes.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *It was given to me by the Gods —* — Emily Dickinson (1862): It was given to me by the Gods — When I was a little Girl — They give us Presents most — you know — When we are new—and small. I kept it in my Hand- I never put it down — I did not dare to eat—or sleep— For fear it wo…
  - *THE DEBT* — Paul Laurence Dunbar (1903): THE DEBT This is the debt I pay Just for one riotous day, Years of regret and grief, Sorrow without relief. Pay it I will to the end-- Until the grave, my friend, Gives me a true release-- Gives me the clasp of peace.…
  - *The impact of a dollar upon the heart* — Stephen Crane (1899): The impact of a dollar upon the heart Smiles warm red light, Sweeping from the hearth rosily upon the white table, With the hanging cool velvet shadows Moving softly upon the door. The impact of a million dollars Is a…

### F40 · Storms and Landscape

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 190 (1.15% of corpus); weighted-mean soft support ≥ 0.65: 116.
- Top authors among hard assignments: Emily Dickinson (24), Sara Teasdale (20), Robert Louis Stevenson (7), Paul Laurence Dunbar (6), D. H. Lawrence (6)
- Keywords: wind, rain, stake, swans, thunder, wind north, storm, wind shifts, gilbert, lightning
- Previous label: Seasons & Landscape; LLM suggestion: Stormy Nature.
- LLM rationale: Poems depict natural elements like storms and winds, often symbolizing turmoil.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Wild Swans* — Edna St. Vincent Millay (1921): WILD SWANS I looked in my heart while the wild swans went over. And what did I see I had not seen before? Only a question less or a question more; Nothing to match the flight of wild birds flying. Tiresome heart, fore…
  - *Home Thoughts* — Claude McKay (1922): HOME THOUGHTS Oh something just now must be happening there! That suddenly and quiveringly here, Amid the city’s noises, I must think Of mangoes leaning o’er the river’s brink, And dexterous Davie climbing high above,…
  - *I bet with every Wind that blew* — Emily Dickinson (1872): I bet with every Wind that blew Tull Nature in chagrin Employed a Fact to visit me And scuttle my Balloon -

### F41 · Bees, Butterflies, and Pollination

- Parent macro: War, Abolition & American Liberty; hard-assigned poems: 123 (0.51% of corpus); weighted-mean soft support ≥ 0.65: 16.
- Top authors among hard assignments: Emily Dickinson (47), John Greenleaf Whittier (2), Paul Laurence Dunbar (1), Percy Bysshe Shelley (1), Claude McKay (1)
- Keywords: bee, bees, wasp, honey, butterfly, butterflies, bumble, clover, build house, sharpe
- Previous label: Flowers & Garden Imagery; LLM suggestion: Insect Imagery.
- LLM rationale: Poems use bees, butterflies, and other insects as central imagery.
- Review note: Made the insect facet more specific to bees, butterflies, and pollination.
- Representative poems:
  - *Least Bee that brew—* — Emily Dickinson (1863): Least Bee that brew— A Honey's Weight The Summer multiply -— Content Her smallest fraction help The Amber Quantity —
  - *What does the bee do?* — Christina Rossetti (1872): What does the bee do? Bring home honey. And what does Father do? Bring home money. And what does Mother do? Lay out the money. And what does baby do? Eat up the honey.
  - *IN A GARDEN.* — Bliss Carman & Richard Hovey (1896): IN A GARDEN. Thought is a garden wide and old For airy creatures to explore, Where grow the great fantastic flowers With truth for honey at the core. There like a wild marauding bee Made desperate by hungry fears, Fro…

### F42 · Religious Reflections and Solace

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 185 (2.31% of corpus); weighted-mean soft support ≥ 0.65: 387.
- Top authors among hard assignments: Felicia Hemans (101), William Wordsworth (11), Percy Bysshe Shelley (10), Julia C. R. Dorr (10), Henry Wadsworth Longfellow (10)
- Keywords: roderick, douglas, oer, eye, ellen, vain, hast, brow, breast, woe
- Previous label: roderick / douglas / oer; LLM suggestion: Religious Reflections and Solace.
- LLM rationale: Poems reflect on faith, despair, and hope in religious contexts.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *SABBATH SONNET.* — Felicia Hemans (1808): SABBATH SONNET. COMPOSED BY MRS HEMANS A FEW DAYS BEFORE HER DEATH, AND DICTATED TO HER BROTHER. How many blessed groups this hour are bending, Thro’ England’s primrose meadow-paths, their way Towards spire and tower,…
  - *(Carrion Comfort) NOT, I'll not, carrion comfort, Despair, not feast on thee;* — Gerard Manley Hopkins (1918): _40 (Carrion Comfort)_ NOT, I'll not, carrion comfort, Despair, not feast on thee; Not untwist--slack they may be--these last strands of man In me or, most weary, cry _I can no more_. I can; Can something, hope, wish…
  - *7. SONG* — Percy Bysshe Shelley (1810): 7. SONG. HOPE. And said I that all hope was fled, That sorrow and despair were mine, That each enthusiast wish was dead, Had sank beneath pale Misery’s shrine.— Seest thou the sunbeam’s yellow glow, That robes with li…

### F43 · Moonlit Romanticism

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 113 (0.64% of corpus); weighted-mean soft support ≥ 0.65: 34.
- Top authors among hard assignments: Vachel Lindsay (8), Percy Bysshe Shelley (6), Emily Dickinson (6), Sara Teasdale (5), W. B. Yeats (5)
- Keywords: moon, eulalie, moons, nights, moonbeam, sky, nimbus, youths maids, night moon, moon tonight
- Previous label: moon / eulalie / nights; LLM suggestion: Moonlit Romanticism.
- LLM rationale: Poems celebrate the moon and romanticize its beauty and symbolism.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Look Down Fair Moon* — Walt Whitman (1865): LOOK DOWN FAIR MOON. Look down fair moon and bathe this scene, Pour softly down night's nimbus floods on faces ghastly, swollen, purple, On the dead on their backs with arms toss'd wide, Pour down your unstinted nimbu…
  - *FRAGMENT: TO THE MOON* — Percy Bysshe Shelley (1810): FRAGMENT: TO THE MOON. Bright wanderer, fair coquette of Heaven, To whom alone it has been given To change and be adored for ever, Envy not this dim world, for never But once within its shadow grew One fair as—
  - *MOONRISE* — D. H. Lawrence (1917): _MOONRISE_ AND who has seen the moon, who has not seen Her rise from out the chamber of the deep, Flushed and grand and naked, as from the chamber Of finished bridegroom, seen her rise and throw Confession of delight…

### F44 · Roman Themes and Tragedy

- Parent macro: Sonnets & Poetic Art; hard-assigned poems: 159 (0.69% of corpus); weighted-mean soft support ≥ 0.65: 21.
- Top authors among hard assignments: Felicia Hemans (15), Lionel Johnson (8), Henry Wadsworth Longfellow (8), Thomas Hardy (7), Oscar Wilde (6)
- Keywords: beatrice, lucretia, rome, bernardo, roman, enter, romes, claudius, judge, exit
- Previous label: Classical Myth & Legendary Drama; LLM suggestion: Classical and Historical Allusions.
- LLM rationale: Poems reference classical myths and historical events in Rome.
- Review note: Separated Roman dramatic and historical evidence from the broader Greek myth facet.
- Representative poems:
  - *FRAGMENT: A ROMAN’S CHAMBER* — Percy Bysshe Shelley (1810): FRAGMENT: A ROMAN’S CHAMBER. 1. In the cave which wild weeds cover Wait for thine aethereal lover; For the pallid moon is waning, O’er the spiral cypress hanging And the moon no cloud is staining. 2. It was once a Rom…
  - *FRANCESCO MARIA DE CONTI.* — Felicia Hemans (1808): FRANCESCO MARIA DE CONTI. THE SHORE OF AFRICA. Pilgrim! whose steps those desert sands explore, Where verdure never spreads its bright array; Know, ’twas on this inhospitable shore From Pompey’s heart the life-blood e…
  - *31* — A. E. Housman (1896): XXXI On Wenlock Edge the wood's in trouble; His forest fleece the Wrekin heaves; The gale, it plies the saplings double, And thick on Severn snow the leaves. 'Twould blow like this through holt and hanger When Uricon…

### F45 · Divine Praise and Adoration

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 124 (1.65% of corpus); weighted-mean soft support ≥ 0.65: 401.
- Top authors among hard assignments: Felicia Hemans (38), Julia C. R. Dorr (17), Henry Wadsworth Longfellow (17), Emily Dickinson (14), Walt Whitman (7)
- Keywords: cyprian, daemon, semichorus, bless god, hassan, god, praise, holy, ahasuerus, victory
- Previous label: cyprian / daemon / semichorus; LLM suggestion: Divine Praise and Adoration.
- LLM rationale: Poems address and praise divine entities and seek spiritual guidance.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *ADDRESS TO THE DEITY.* — Felicia Hemans (1808): ADDRESS TO THE DEITY. WRITTEN AT THE AGE OF ELEVEN. The infant muse, Jehovah! would aspire To swell the adoration of the lyre: Source of all good! oh, teach my voice to sing Thee, from whom Nature’s genuine beauties s…
  - *SONG OF CHANGE* — Edgar Lee Masters (1916): Deep thought that comes through stainless skies; Pure moods that arch the fancy’s birth; Sweet sorrow, clear in youthful eyes; Soft laughter, speaking maiden mirth;— Such gifts were thine, ere time o’ercast The sunshi…
  - *Awake ye muses nine, sing me a strain divine,* — Emily Dickinson (1850): Awake ye muses nine, sing me a strain divine, Unwind the solemn twine, and tie my Valentine! Oh the Earth was made for lovers, for damsel, and hopeless swain, For sighing, and gentle whispering, and unity made of twai…

### F46 · Flora and Landscape

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 158 (3.11% of corpus); weighted-mean soft support ≥ 0.65: 333.
- Top authors among hard assignments: Felicia Hemans (75), Julia C. R. Dorr (16), William Cullen Bryant (15), George Meredith (14), Henry Wadsworth Longfellow (14)
- Keywords: flowers, lalla, oer, lalla rookh, rookh, leaves, light, summer, song, young
- Previous label: flowers / lalla / oer; LLM suggestion: Floral and Nature Imagery.
- LLM rationale: Poems use floral imagery and nature scenes to convey emotions and themes.
- Review note: Shortened the floral and nature label to distinguish it from garden-focused facets.
- Representative poems:
  - *O Tan-Faced Prairie-Boy* — Walt Whitman (1865): O TAN-FACED PRAIRIE-BOY. O tan-faced prairie-boy, Before you came to camp came many a welcome gift, Praises and presents came and nourishing food, till at last among the recruits, You came, taciturn, with nothing to g…
  - *SEEK BY THE SILVERY DARRO.* — Felicia Hemans (1808): SEEK BY THE SILVERY DARRO. Seek by the silvery Darro, Where jasmine flowers have blown: There hath she left no footsteps? --Weep, weep! the maid is gone! Seek where Our Lady’s image Smiles o’er the pine-hung steep: He…
  - *"UPON THE MOUNTAIN'S DISTANT HEAD."* — William Cullen Bryant (1821): "UPON THE MOUNTAIN'S DISTANT HEAD." Upon the mountain's distant head, With trackless snows for ever white, Where all is still, and cold, and dead, Late shines the day's departing light. But far below those icy rocks,…

### F47 · Nocturnal and Celestial Themes

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 159 (0.92% of corpus); weighted-mean soft support ≥ 0.65: 104.
- Top authors among hard assignments: Emily Dickinson (36), Sara Teasdale (10), Henry Wadsworth Longfellow (9), Percy Bysshe Shelley (6), Bliss Carman (6)
- Keywords: stars, star, orion, sun, melchior, visible forms, light, night, shine, moon
- Previous label: Night, Stars & Dreams; LLM suggestion: Nocturnal and Celestial Themes.
- LLM rationale: Poems focus on night, stars, and the celestial beauty of the heavens.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *EVENING* — Percy Bysshe Shelley (1810): EVENING. TO HARRIET. O thou bright Sun! beneath the dark blue line Of western distance that sublime descendest, And, gleaming lovelier as thy beams decline, Thy million hues to every vapour lendest, And, over cobweb l…
  - *Valley Candle* — Wallace Stevens (1923): Valley Candle My candle burned alone in an immense valley. Beams of the huge night converged upon it, Until the wind blew. Then beams of the huge night Converged upon its image, Until the wind blew.
  - *The Star Sirius* — George Meredith (1851): THE STAR SIRIUS BRIGHT Sirius! that when Orion pales To dotlings under moonlight still art keen With cheerful fervour of a warrior’s mien Who holds in his great heart the battle-scales: Unquenched of flame though swif…

### F48 · Rivers and Reflections

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 110 (1.14% of corpus); weighted-mean soft support ≥ 0.65: 147.
- Top authors among hard assignments: Henry Wadsworth Longfellow (18), Felicia Hemans (16), Robert Louis Stevenson (11), Percy Bysshe Shelley (8), William Cullen Bryant (8)
- Keywords: brook, river, stream, wanderer, sebastian, cit, rivers, waters, brooklet, thyrsis
- Previous label: brook / river / stream; LLM suggestion: River and Stream Reflections.
- LLM rationale: Poems reflect on rivers and streams as symbols of life and memory.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *THE RIVER CLWYD IN NORTH WALES.* — Felicia Hemans (1808): THE RIVER CLWYD IN NORTH WALES. O Cambrian river! with slow music gliding By pastoral hills, old woods, and ruin’d towers; Now midst thy reeds and golden willows hiding, Now gleaming forth by some rich bank of flowers…
  - *Inscription on the Shanklin Fountain* — Henry Wadsworth Longfellow (1882): O traveller, stay thy weary feet; Drink of this fountain, pure and sweet; It flows for rich and poor the same. Then go thy way, remembering still The wayside well beneath the hill, The cup of water in His name.
  - *III. The Fire Sermon* — T. S. Eliot (1922): III. THE FIRE SERMON The river’s tent is broken: the last fingers of leaf Clutch and sink into the wet bank. The wind Crosses the brown land, unheard. The nymphs are departed. Sweet Thames, run softly, till I end my s…

### F49 · Kings and Monarchy

- Parent macro: Flowers, Gardens & Natural Imagery; hard-assigned poems: 149 (1.03% of corpus); weighted-mean soft support ≥ 0.65: 44.
- Top authors among hard assignments: Rudyard Kipling (15), Emily Dickinson (12), Edwin Arlington Robinson (12), William Wordsworth (7), Walt Whitman (6)
- Keywords: king, bedivere, merlin, clive, shakespeare, dagonet, csar, arthur, lamorak, laud
- Previous label: king / bedivere / merlin; LLM suggestion: Monarchic Imagery and Symbolism.
- LLM rationale: Poems use monarchic figures and legends to convey themes of power and loyalty.
- Review note: Replaced abstract monarchic imagery with a plain label for kingship and monarchy.
- Representative poems:
  - *From his slim Palace in the Dust* — Emily Dickinson (1874): From his slim Palace in the Dust He relegates the Realm, More loyal for the exody That has befallen him.
  - *If I were a Queen* — Christina Rossetti (1872): If I were a Queen, What would I do? I’d make you King, And I’d wait on you. If I were a King, What would I do? I’d make you Queen, For I’d marry you.
  - *Xiii. Addressed To Haydon* — John Keats (1817): XIII. ADDRESSED TO HAYDON. Highmindedness, a jealousy for good, A loving-kindness for the great man's fame, Dwells here and there with people of no name, In noisome alley, and in pathless wood: And where we think the…

### F50 · Hunting and Jungle Narratives

- Parent macro: Faith, Mortality & Spiritual Reflection; hard-assigned poems: 155 (0.76% of corpus); weighted-mean soft support ≥ 0.65: 11.
- Top authors among hard assignments: Rudyard Kipling (28), E. Pauline Johnson (7), Robert Louis Stevenson (6), Emily Dickinson (5), Henry Wadsworth Longfellow (5)
- Keywords: pantagruel, hunting, jungle, mondamin, chibiabos, elephants, hiawatha, wolf, pack, tiger
- Previous label: pantagruel / hunting / jungle; LLM suggestion: Hunting and Jungle Narratives.
- LLM rationale: Poems depict hunting scenes and jungle settings, often with a focus on mortality.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *What of the hunting, hunter bold?* — Rudyard Kipling (1913): What of the hunting, hunter bold? Brother, the watch was long and cold. What of the quarry ye went to kill? Brother, he crops in the jungle still. Where is the power that made your pride? Brother, it ebbs from my flan…
  - *TRAVELS* — Robert Louis Stevenson (1885): I should like to rise and go Where the golden apples grow;— Where below another sky Parrot islands anchored lie, And, watched by cockatoos and goats, Lonely Crusoes building boats;— Where in sunshine reaching out East…
  - *Mending Wall* — Robert Frost (1914): Mending Wall SOMETHING there is that doesn't love a wall, That sends the frozen-ground-swell under it, And spills the upper boulders in the sun; And makes gaps even two can pass abreast. The work of hunters is another…

### F51 · Greek Myth and Classical Allusion

- Parent macro: Sonnets & Poetic Art; hard-assigned poems: 131 (0.91% of corpus); weighted-mean soft support ≥ 0.65: 55.
- Top authors among hard assignments: Edgar Lee Masters (14), Felicia Hemans (13), Percy Bysshe Shelley (10), Oscar Wilde (7), George Meredith (7)
- Keywords: cyclops, ulysses, attila, silenus, panthea, leg, prometheus, asia, chorus, golden
- Previous label: Classical Myth & Legendary Drama; LLM suggestion: Classical Mythological References.
- LLM rationale: Poems draw on classical myths and legendary figures for thematic and symbolic content.
- Review note: Specified the Greek classical evidence to distinguish it from epic saga and Roman drama facets.
- Representative poems:
  - *At Rest* — Julia C. R. Dorr (1871): AT REST “‘When Greek meets Greek,’ you know,” he sadly said, “‘Then comes the tug of war.’ I deem him great, And own him wise and good. Yet adverse fate Hath made us enemies. If I were dead, And buried deep with grave…
  - *Greece* — Henry David Thoreau (1895): GREECE When life contracts into a vulgar span, And human nature tires to be a man, I thank the Gods for Greece, That permanent realm of peace. For as the rising moon far in the night Chequers the shade with her foreru…
  - *THE WHITE LIGHTS (BROADWAY, 1906)* — Edwin Arlington Robinson (1910): When in from Delos came the gold That held the dream of Pericles, When first Athenian ears were told The tumult of Euripides, When men met Aristophanes, Who fledged them with immortal quills— Here, where the time knew…

### F52 · Mountain and River Scenery

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 192 (0.95% of corpus); weighted-mean soft support ≥ 0.65: 54.
- Top authors among hard assignments: E. Pauline Johnson (14), Bliss Carman (11), Henry Wadsworth Longfellow (10), John Greenleaf Whittier (8), Edgar Lee Masters (7)
- Keywords: rustum, sohrab, kelpie, mountain, river, trail, hills, oxus, mountains, stream
- Previous label: rustum / sohrab / kelpie; LLM suggestion: Mountain and River Scenery.
- LLM rationale: Poems describe mountainous and riverine landscapes, emphasizing natural beauty and solitude.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Mountain Water* — Sara Teasdale (1926): You have taken a drink from a wild fountain Early in the year; There is nowhere to go from the top of a mountain But down, my dear; And the springs that flow on the floor of the valley Will never seem fresh or clear F…
  - *The Hills erect ther Purple Heads* — Emily Dickinson (1863): The Hills erect ther Purple Heads The Rivers lean to see Yet Man has not of all the Throng A Curiosity.
  - *Shadow River Muskoka* — E. Pauline Johnson (1912): SHADOW RIVER MUSKOKA A stream of tender gladness, Of filmy sun, and opal tinted skies; Of warm midsummer air that lightly lies In mystic rings, Where softly swings The music of a thousand wings That almost tones to sa…

### F53 · Flowers and Garden Sentiment

- Parent macro: Romantic Love & Domestic Relations; hard-assigned poems: 106 (1.44% of corpus); weighted-mean soft support ≥ 0.65: 313.
- Top authors among hard assignments: Felicia Hemans (38), Percy Bysshe Shelley (11), Julia C. R. Dorr (9), Paul Laurence Dunbar (7), Henry Timrod (7)
- Keywords: endymion, flower, flowers, mea, ringlet, fairy, human, spirit, gentle, faint
- Previous label: Flowers & Garden Imagery; LLM suggestion: Floral and Garden Symbolism.
- LLM rationale: Poems use floral imagery and garden settings to convey themes of beauty and sentiment.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *Mabel Osborne* — Edgar Lee Masters (1915): Your red blossoms amid green leaves Are drooping, beautiful geranium! But you do not ask for water. You cannot speak! You do not need to speak— Everyone knows that you are dying of thirst, Yet they do not bring water!…
  - *MOORISH BRIDAL-SONG.* — Felicia Hemans (1808): MOORISH BRIDAL-SONG. The citron-groves their fruit and flowers were strewing Around a Moorish palace, while the sigh Of low sweet summer winds the branches wooing With music through their shadowy bowers went by; Music…
  - *Flower-Life* — Henry Timrod (1860): Flower-Life I think that, next to your sweet eyes, And pleasant books, and starry skies, I love the world of flowers; Less for their beauty of a day, Than for the tender things they say, And for a creed I've held alwa…

### F54 · War, Liberty, and Memory

- Parent macro: Flowers, Gardens & Natural Imagery; hard-assigned poems: 142 (1.20% of corpus); weighted-mean soft support ≥ 0.65: 109.
- Top authors among hard assignments: Felicia Hemans (25), Walt Whitman (11), Rudyard Kipling (8), Edgar Lee Masters (8), Alfred Noyes (7)
- Keywords: england, victory, battle, brave, banner, flag, waring, fame, fight, war
- Previous label: War & National Liberty; LLM suggestion: Heroic Battle Narratives.
- LLM rationale: Excerpts depict valorous combat and national pride in conflict.
- Review note: Removed the unsupported heroic-battle framing and preserved war, liberty, and remembrance.
- Representative poems:
  - *’Tis Seasons since the Dimpled War* — Emily Dickinson (1881): ’Tis Seasons since the Dimpled War In which we each were Conqueror And each of us were slain And Centuries twill be and more Another Massacre before So modest and so vain — Without a Formula we fought Each was to each…
  - *Galahad, Knight Who Perished* — Vachel Lindsay (1914): Galahad, Knight Who Perished A Poem Dedicated to All Crusaders against the International and Interstate Traffic in Young Girls Galahad... soldier that perished... ages ago, Our hearts are breaking with shame, our tear…
  - *TO THE MEMORY OF SIR H—Y E—LL—S,* — Felicia Hemans (1808): TO THE MEMORY OF SIR H--Y E--LL--S, WHO FELL IN THE BATTLE OF WATERLOO. “Happy are they who die in youth, when their renown is around them.”--Ossian. Weep’st thou for him, whose doom was seal’d On England’s proudest b…

### F55 · Haunted Houses and Ghostly Tales

- Parent macro: Night, Stars & Dream; hard-assigned poems: 137 (0.85% of corpus); weighted-mean soft support ≥ 0.65: 35.
- Top authors among hard assignments: Emily Dickinson (19), Thomas Hardy (11), Edwin Arlington Robinson (6), Henry Wadsworth Longfellow (6), Robert Louis Stevenson (5)
- Keywords: house, haunted, daunted, ghosts, ear place, sense mystery, fear sense, mystery spirit, rooms, whisper ear
- Previous label: house / haunted / daunted; LLM suggestion: Haunted Houses and Ghostly Tales.
- LLM rationale: Excerpts describe eerie, abandoned buildings and spectral presences.
- Review note: Accepted the evidence-grounded LLM wording after review.
- Representative poems:
  - *The Props assist the House* — Emily Dickinson (1863): The Props assist the House Until the House is built And then the Props withdraw And adequate, erect, The House support itself And cease to recollect The Auger and the Carpenter — Just such a retrospect Hath the perfec…
  - *The Tavern* — Edwin Arlington Robinson (1897): Whenever I go by there nowadays And look at the rank weeds and the strange grass, The torn blue curtains and the broken glass, I seem to be afraid of the old place; And something stiffens up and down my face, For all…
  - *Sonnet IV* — Edna St. Vincent Millay (1917): IV Not in this chamber only at my birth-- When the long hours of that mysterious night Were over, and the morning was in sight-- I cried, but in strange places, steppe and firth I have not seen, through alien grief an…

### F56 · Bells and Chimes

- Parent macro: Seasons, Weather & Landscape; hard-assigned poems: 82 (0.41% of corpus); weighted-mean soft support ≥ 0.65: 31,086.
- Top authors among hard assignments: Emily Dickinson (7), Henry Wadsworth Longfellow (4), Eugene Field (3), Julia C. R. Dorr (3), Christina Rossetti (3)
- Keywords: bells, christmas, joseph, chimes, mary, dingdong, lynn, bell, ding, dong
- Previous label: bells / christmas / joseph; LLM suggestion: Bells and Chimes.
- LLM rationale: The excerpts emphasize the sounds and imagery of bells and chimes, reflecting their significance in the poems.
- Review note: Removed the Christmas-specific label and retained the recurring bell and chime motif.
- Representative poems:
  - *Joy-Bells* — Siegfried Sassoon (1918): JOY-BELLS Ring your sweet bells; but let them be farewells To the green-vista'd gladness of the past That changed us into soldiers; swing your bells To a joyful chime; but let it be the last. What means this metal in…
  - *A Christmas Sonnet* — Julia C. R. Dorr (1871): A CHRISTMAS SONNET I wake at midnight from a slumber deep. Hark! are the clear stars singing? Sweet and low, As from far skies, floats music’s liquid flow, Waking earth’s happy children from their sleep. Now, from the…
  - *When Bells stop ringing - Church — begins —* — Emily Dickinson (1862): When Bells stop ringing - Church — begins — The Positive — of Bells— When Cogs — stop - that's Circumference — The Ultimate — of Wheels.

### F57 · Chivalric Romance

- Parent macro: Sonnets & Poetic Art; hard-assigned poems: 172 (1.05% of corpus); weighted-mean soft support ≥ 0.65: 21.
- Top authors among hard assignments: Henry Wadsworth Longfellow (18), Alfred, Lord Tennyson (8), Felicia Hemans (7), Rudyard Kipling (7), Robert Browning (6)
- Keywords: knight, king, gareth, lancelot, queen, arthur, tristram, merlin, launcelot, knights
- Previous label: Classical Myth & Legendary Drama; LLM suggestion: Chivalric Imagery.
- LLM rationale: Excerpts depict knights, squires, and legendary figures like Merlin and Vivian, emphasizing medieval chivalric themes.
- Review note: Removed the named Arthurian cycle and generalized to chivalric romance.
- Representative poems:
  - *KNIGHTS AND LADIES* — A. A. Milne (1924): KNIGHTS AND LADIES There is in my old picture-book A page at which I like to look, Where knights and squires come riding down The cobbles of some steep old town, And ladies from beneath the eaves Flutter their bravest…
  - *Merlin: I* — Edwin Arlington Robinson (1917): “Gawaine, Gawaine, what look ye for to see, So far beyond the faint edge of the world? D’ye look to see the lady Vivian, Pursued by divers ominous vile demons That have another king more fierce than ours? Or think ye…
  - *Specimen Of An Induction To A Poem* — John Keats (1817): SPECIMEN OF AN INDUCTION TO A POEM. Lo! I must tell a tale of chivalry; For large white plumes are dancing in mine eye. Not like the formal crest of latter days: But bending in a thousand graceful ways; So graceful, t…

### F58 · Yearning and Separation

- Parent macro: Sea Voyages & Maritime Life; hard-assigned poems: 81 (0.44% of corpus); weighted-mean soft support ≥ 0.65: 42.
- Top authors among hard assignments: Sara Teasdale (15), W. B. Yeats (4), Paul Laurence Dunbar (3), Emily Dickinson (3), Edgar Lee Masters (3)
- Keywords: wed, live love, white birds, austerities, beat beats, seagrasses, follow leads, bough silent, body dark, peace flows
- Previous label: wed / live love / white birds; LLM suggestion: Yearning and Separation.
- LLM rationale: Excerpts express longing for absent loved ones and the pain of separation.
- Review note: Kept separation distinct from the reunion-focused romantic facet.
- Representative poems:
  - *I WOULD WE HAD NOT MET AGAIN.* — Felicia Hemans (1808): I WOULD WE HAD NOT MET AGAIN. I would we had not met again! I had a dream of thee, Lovely, though sad, on desert-plain-- Mournful on midnight sea. What though it haunted me by night, And troubled through the day? It t…
  - *She of the Dancing Feet Sings* — Countee Cullen (1925): _She of the Dancing Feet Sings_ (_To Ottie Graham_) “And what would I do in heaven, pray, Me with my dancing feet, And limbs like apple boughs that sway When the gusty rain winds beat? And how would I thrive in a perf…
  - *A FRIEND'S WISH. To C. W. S.* — Bliss Carman & Richard Hovey (1896): A FRIEND'S WISH. To C. W. S. Give me your last _Aloha_, When I go out of sight, Over the dark rim of the sea Into the Polar night! And all the Northland give you _Skoal_ for the voyage begun, When your bright summer s…

## CSV layout

The first columns are the canonical poem ID, title, author, year, and book. Two-Tier columns hold macro/facet assignments and scores. Soft HDBSCAN columns hold hard status, all 59 raw membership strengths for each aggregation method, and weighted-mean top-five values/shares. D-ETM columns hold a presence flag, all 30 posterior probabilities, and the top five D-ETM topics. D-ETM fields are blank where no live D-ETM profile exists.
