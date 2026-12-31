#!/usr/bin/env python3
"""WP2.2 Stage 06: Merge Methods A, B, C, D + P0 seed into normalized relational tables & unified provenance.

Enforces full offline WordNet 3.0 polysemy screening across EVERY candidate (not only Method B rows),
strict 15-domain validation, Roman-numeral/OCR-noise filtering, and conservative clear-stratum admission
(>=0.90 clear-hit precision target).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd
import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import (
    atomic_write_json,
    atomic_write_parquet,
    git_commit_sha,
    load_config,
    resolve_path,
    utc_now_iso,
)
from wp2.scanner.lib.tokenizer import TOKEN_RE, normalize_key

ROMAN_NUMERAL_RE = re.compile(r"^[ivxlcdm]+$", re.I)
LATIN_BINOMIAL_RE = re.compile(r"^[A-Z][a-z]{3,}\s+[a-z]{3,}$")
OCR_BAD_PHRASE_WORDS = {"from", "with", "into", "upon", "under", "over", "between", "about", "after", "before", "their", "these", "those", "which", "where", "there", "shall", "would", "could", "should", "called", "also", "some", "many", "more", "most", "very", "such", "other", "last", "first", "next", "only"}
NON_BIRD_HEADING_TOKENS = {"gland", "glands", "bone", "bones", "muscle", "muscles", "nerve", "nerves", "artery", "vein", "vessel", "skull", "vertebra", "pelvis", "rib", "ribs", "stomach", "intestine", "liver", "kidney", "lung", "lungs", "trachea", "syrinx", "untie"}

# High-risk common English homographs / polysemous forms that MUST NEVER receive standalone_strong
HIGH_RISK_HOMOGRAPHS: dict[str, tuple[str, str]] = {
    "crane": ("context_required", "CTX_HOMOGRAPH_CRANE"),
    "swallow": ("context_required", "CTX_HOMOGRAPH_SWALLOW"),
    "bill": ("context_required", "CTX_HOMOGRAPH_BILL"),
    "kite": ("context_required", "CTX_HOMOGRAPH_KITE"),
    "lark": ("standalone_weak", "CTX_HOMOGRAPH_LARK"),
    "wing": ("context_required", "CTX_HOMOGRAPH_WING_OR_PLUME"),
    "plume": ("context_required", "CTX_HOMOGRAPH_WING_OR_PLUME"),
    "feather": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "nest": ("standalone_weak", "CTX_AVIAN_SAME_STANZA"),
    "egg": ("context_required", "CTX_AVIAN_SAME_STANZA"),
    "brood": ("context_required", "CTX_AVIAN_SAME_STANZA"),
    "brooding": ("context_required", "CTX_AVIAN_SAME_STANZA"),
    "hatch": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "cage": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "net": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "snare": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "gin": ("manual_only", ""),
    "lure": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "soar": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "swoop": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "hover": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "flutter": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "perch": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "roost": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "flock": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "flight": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "pinion": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "quill": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "down": ("manual_only", ""),
    "crest": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "comb": ("manual_only", ""),
    "crop": ("manual_only", ""),
    "spur": ("manual_only", ""),
    "claw": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "talon": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "beak": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "hawk": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "gull": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "crow": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "rook": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "jay": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "martin": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "swift": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "drake": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "rail": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "ruff": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "reeve": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "hobby": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "merlin": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "harrier": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "diver": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "snipe": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "bunting": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "cardinal": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "secretary": ("manual_only", ""),
    "weaver": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "butcher": ("manual_only", ""),
    "cock": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "hen": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "duck": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "goose": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "turkey": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "teal": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "shag": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "knot": ("manual_only", ""),
    "pip": ("manual_only", ""),
    "tit": ("manual_only", ""),
    "chat": ("manual_only", ""),
    "booby": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "loon": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "coot": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "mew": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "coop": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "stoop": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "peck": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "preen": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "chirp": ("standalone_weak", "CTX_VOCAL_GENERIC"),
    "twitter": ("standalone_weak", "CTX_VOCAL_GENERIC"),
    "warble": ("context_required", "CTX_VOCAL_GENERIC"),
    "trill": ("context_required", "CTX_VOCAL_GENERIC"),
    "carol": ("context_required", "CTX_VOCAL_GENERIC"),
    "pipe": ("manual_only", ""),
    "whistle": ("manual_only", ""),
    "coo": ("standalone_weak", "CTX_VOCAL_GENERIC"),
    "hoot": ("standalone_weak", "CTX_VOCAL_GENERIC"),
    "croak": ("context_required", "CTX_VOCAL_GENERIC"),
    "screech": ("context_required", "CTX_VOCAL_GENERIC"),
    "cackle": ("standalone_weak", "CTX_VOCAL_GENERIC"),
    "cluck": ("standalone_weak", "CTX_VOCAL_GENERIC"),
    "quack": ("standalone_weak", "CTX_VOCAL_GENERIC"),
    "peep": ("context_required", "CTX_VOCAL_GENERIC"),
    "chatter": ("context_required", "CTX_VOCAL_GENERIC"),
    "gobble": ("context_required", "CTX_VOCAL_GENERIC"),
    "honk": ("standalone_weak", "CTX_VOCAL_GENERIC"),
    "squawk": ("standalone_weak", "CTX_VOCAL_GENERIC"),
    "halcyon": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "phoenix": ("standalone_strong", ""),
    "roc": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "griffin": ("context_required", "CTX_AVIAN_NEARBY_12"),
    "cockatrice": ("standalone_weak", "CTX_AVIAN_NEARBY_12"),
    "turtle": ("context_required", "CTX_AVIAN_NEARBY_12"),  # turtledove vs reptile turtle
    "quail": ("context_required", "CTX_AVIAN_NEARBY_12"),   # verb 'quail' (flinch) vs bird quail
    "feathery": ("standalone_weak", "CTX_AVIAN_NEARBY_12"), # often figurative (feathery snow/ferns)
    "brent": ("context_required", "CTX_AVIAN_NEARBY_12"),   # proper name / Scots 'brent' vs brent goose
    "brant": ("context_required", "CTX_AVIAN_NEARBY_12"),   # proper name vs brant goose
    "pounce": ("context_required", "CTX_AVIAN_NEARBY_12"),  # general verb pounce vs falconry talon
    "dorking": ("context_required", "CTX_AVIAN_NEARBY_12"), # town Dorking vs Dorking fowl
    "jess": ("context_required", "CTX_AVIAN_NEARBY_12"),    # proper name Jess vs falconry jess
    "cuckoo": ("standalone_strong", ""),
    "robin": ("standalone_strong", ""),
    "dove": ("standalone_strong", ""),
    "swan": ("standalone_strong", ""),
    "eagle": ("standalone_strong", ""),
    "owl": ("standalone_strong", ""),
    "thrush": ("standalone_strong", ""),
    "nightingale": ("standalone_strong", ""),
    "skylark": ("standalone_strong", ""),
    "sparrow": ("standalone_strong", ""),
    "finch": ("standalone_strong", ""),
    "blackbird": ("standalone_strong", ""),
    "wren": ("standalone_strong", ""),
    "pigeon": ("standalone_strong", ""),
    "falcon": ("standalone_strong", ""),
    "heron": ("standalone_strong", ""),
    "kingfisher": ("standalone_strong", ""),
    "raven": ("standalone_strong", ""),
    "bird": ("standalone_strong", ""),
    "songbird": ("standalone_strong", ""),
    "birdsong": ("standalone_strong", ""),
    "caw": ("standalone_strong", ""),
}

# Explicit vetted non-avian/proper-name/general-English exclusions that appear as provincial/archaic bird nicknames or OCR headings
REJECT_NON_AVIAN_COLLISIONS = {
    "sky", "air", "wind", "tree", "trees", "wood", "woods", "forest", "grove", "bough", "branch",
    "leaf", "leaves", "spring", "summer", "autumn", "winter", "dawn", "morning", "evening", "dusk",
    "song", "songs", "sing", "sings", "sang", "sung", "singing", "singer", "music", "musical",
    "melody", "note", "notes", "tune", "voice", "sound", "cry", "cries", "call", "calls",
    "fly", "flies", "flew", "flown", "flying", "sun", "moon", "star", "cloud", "rain", "sea",
    "river", "field", "meadow", "hill", "valley", "garden", "rose", "flower", "grass", "earth",
    "heaven", "angel", "spirit", "soul", "hope", "love", "death", "time", "night", "day",
    "crew", "beard", "tyrant", "mantle", "flush", "armed", "pillow", "passage", "victim",
    "gaunt", "hammer", "kate", "cape", "career", "billy", "bobby", "charlie", "dick", "harry",
    "jack", "jenny", "jimmy", "joey", "john", "johnny", "maggie", "mary", "molly", "nan", "ned",
    "peggy", "peter", "philip", "polly", "richard", "robert", "sally", "sam", "tom", "tommy",
    "will", "willy", "king", "queen", "prince", "lord", "lady", "knight", "bishop", "monk",
    "friar", "nun", "parson", "curate", "vicar", "pope", "soldier", "sailor", "shepherd",
    "miller", "tailor", "cobbler", "tinker", "baker", "carpenter", "mason", "smith", "barber",
    "doctor", "lawyer", "judge", "clerk", "watchman", "herald", "messenger", "pilot", "scout",
    "guide", "guard", "sentinel", "prisoner", "captive", "slave", "beggar", "thief", "rogue",
    "fool", "clown", "jester", "dandy", "beau", "belle", "bride", "widow", "orphan", "babe",
    "baby", "child", "boy", "girl", "maid", "maiden", "wife", "mother", "father", "brother",
    "sister", "cousin", "uncle", "aunt", "friend", "foe", "enemy", "stranger", "guest", "host",
    "owner", "master", "mistress", "servant", "queen", "emperor", "sultan", "chief", "captain",
    "general", "major", "colonel", "admiral", "sergeant", "corporal", "trooper", "drummer",
    "piper", "fiddler", "harper", "trumpeter", "bugler", "singer", "dancer", "runner", "jumper",
    "climber", "creeper", "crawler", "walker", "wader", "swimmer", "glider", "flyer", "flier",
    "hoverer", "soarer", "skimmer", "plunger", "dipper", "catcher", "hunter", "killer", "eater",
    "feeder", "pecking", "picking", "scratching", "digging", "boring", "drilling", "hammering",
    "tapping", "knocking", "striking", "beating", "flapping", "waving", "shaking", "trembling",
    "quivering", "shivering", "darting", "gliding", "wheeling", "circling", "turning", "twisting",
    "spinning", "whirling", "rolling", "tumbling", "falling", "dropping", "sinking", "rising",
    "mounting", "climbing", "ascending", "descending", "alighting", "settling", "resting",
    "sleeping", "waking", "watching", "waiting", "listening", "hearing", "seeing", "looking",
    "gazing", "staring", "peering", "peeping", "blinking", "winking", "nodding", "bowing",
    "bending", "stooping", "crouching", "hiding", "lurking", "skulking", "fleeing", "escaping",
    "chasing", "pursuing", "following", "leading", "guiding", "driving", "herding", "gathering",
    "flocking", "swarming", "crowding", "thronging", "packing", "pairing", "mating", "courting",
    "wooing", "kissing", "billing", "cooing", "building", "weaving", "lining", "laying", "sitting",
    "hatching", "rearing", "feeding", "nursing", "guarding", "defending", "fighting", "battling",
    "warring", "striking", "wounding", "killing", "dying", "perishing", "rotting", "decaying",
    "mouldering", "crumbling", "vanishing", "fading", "passing", "leaving", "departing", "returning",
    "coming", "going", "wandering", "roaming", "roving", "straying", "drifting", "floating",
    "sailing", "rowing", "steering", "anchoring", "landing", "docking", "harbour", "harbor",
    "haven", "port", "bay", "cove", "gulf", "strait", "channel", "sound", "fjord", "inlet",
    "estuary", "delta", "marsh", "fen", "bog", "mire", "swamp", "moor", "heath", "down", "downs",
    "wold", "weald", "chase", "park", "chase", "glade", "clearing", "thicket", "copse", "coppice",
    "brake", "briar", "brier", "bramble", "thorn", "hawthorn", "blackthorn", "gorse", "furze",
    "broom", "heather", "ling", "fern", "bracken", "reed", "reeds", "rush", "rushes", "sedge",
    "bulrush", "flag", "iris", "lily", "lotus", "moss", "lichen", "ivy", "holly", "mistletoe",
    "oak", "ash", "elm", "beech", "birch", "alder", "willow", "osier", "poplar", "aspen", "pine",
    "fir", "spruce", "larch", "cedar", "yew", "cypress", "laurel", "myrtle", "olive", "palm",
    "fig", "vine", "apple", "pear", "plum", "cherry", "peach", "apricot", "almond", "walnut",
    "chestnut", "hazel", "acorn", "berry", "berries", "grain", "corn", "wheat", "barley", "oats",
    "rye", "millet", "hemp", "flax", "clover", "thyme", "sage", "mint", "rue", "rosemary",
    "lavender", "poppy", "daisy", "buttercup", "primrose", "cowslip", "violet", "pansy", "bluebell",
    "snowdrop", "crocus", "daffodil", "tulip", "hyacinth", "jasmine", "honeysuckle", "woodbine",
    "eglantine", "dogrose", "may", "blossom", "bloom", "bud", "petal", "stem", "stalk", "root",
    "bark", "trunk", "limb", "twig", "spray", "sprig", "shoot", "sprout", "seed", "kernel", "nut",
    "shell", "husk", "chaff", "straw", "hay", "stubble", "furrow", "plough", "plow", "harrow",
    "spade", "hoe", "rake", "scythe", "sickle", "flail", "mill", "barn", "byre", "stable", "sty",
    "fold", "pen", "shed", "hut", "cot", "cottage", "cabin", "lodge", "hall", "manor", "grange",
    "farm", "steading", "croft", "hamlet", "village", "town", "city", "burgh", "borough", "shire",
    "county", "parish", "ward", "precinct", "district", "quarter", "street", "lane", "alley",
    "court", "yard", "square", "green", "common", "heath", "road", "way", "path", "track", "trail",
    "bridge", "ford", "ferry", "pier", "quay", "wharf", "jetty", "mole", "breakwater", "lighthouse",
    "beacon", "tower", "spire", "steeple", "belfry", "turret", "battlement", "rampart", "bastion",
    "citadel", "castle", "fort", "fortress", "keep", "donjon", "dungeon", "vault", "crypt", "cellar",
    "garret", "attic", "loft", "rafter", "beam", "joist", "gable", "eaves", "thatch", "slate",
    "tile", "shingle", "chimney", "flue", "hearth", "mantel", "grate", "fender", "poker", "tongs",
    "shovel", "bellows", "kettle", "pot", "pan", "dish", "plate", "bowl", "cup", "mug", "jug",
    "pitcher", "ewer", "basin", "tub", "cask", "barrel", "keg", "vat", "tun", "butt", "pipe",
    "bottle", "flask", "flagon", "goblet", "chalice", "beaker", "tankard", "glass", "mirror",
    "window", "casement", "lattice", "shutter", "blind", "curtain", "drapery", "tapestry", "carpet",
    "rug", "mat", "cushion", "bolster", "mattress", "blanket", "sheet", "quilt", "coverlet",
    "counterpane", "canopy", "curtain", "valance", "fringe", "tassel", "cord", "ribbon", "lace",
    "velvet", "silk", "satin", "damask", "brocade", "linen", "cambric", "muslin", "gauze", "tulle",
    "wool", "tweed", "serge", "flannel", "felt", "frieze", "homespun", "canvas", "burlap", "sackcloth",
    "leather", "suede", "fur", "pelt", "hide", "fleece", "horn", "hoof", "ivory", "amber", "coral",
    "pearl", "jade", "agate", "onyx", "opal", "ruby", "emerald", "sapphire", "diamond", "topaz",
    "garnet", "amethyst", "turquoise", "beryl", "jasper", "quartz", "flint", "chalk", "lime",
    "clay", "loam", "marl", "peat", "turf", "sod", "sand", "gravel", "shingle", "pebble", "boulder",
    "crag", "cliff", "scar", "tor", "peak", "summit", "ridge", "crest", "slope", "bank", "brae",
    "glen", "dale", "vale", "combe", "dingle", "dell", "hollow", "gully", "gorge", "ravine",
    "chasm", "abyss", "cavern", "cave", "grotto", "den", "lair", "burrow", "warren", "earth",
    "hole", "pit", "shaft", "mine", "quarry", "well", "spring", "fountain", "pool", "pond", "tarn",
    "mere", "loch", "lough", "lake", "lagoon", "brook", "beck", "burn", "rill", "rivulet", "stream",
    "creek", "torrent", "cascade", "cataract", "waterfall", "rapid", "eddy", "whirlpool", "ripple",
    "wave", "billow", "breaker", "roller", "swell", "surge", "tide", "current", "drift", "spray",
    "foam", "froth", "spume", "mist", "fog", "haze", "vapour", "vapor", "steam", "smoke", "soot",
    "ash", "ashes", "cinder", "ember", "spark", "flame", "blaze", "glow", "glare", "flash", "gleam",
    "glint", "glimmer", "shimmer", "sparkle", "twinkle", "shine", "sheen", "lustre", "luster",
    "radiance", "splendour", "splendor", "glory", "beam", "ray", "shaft", "streak", "stripe",
    "band", "bar", "ring", "circle", "arc", "arch", "bow", "curve", "bend", "twist", "coil",
    "spiral", "loop", "knot", "link", "chain", "bond", "tie", "cord", "rope", "line", "thread",
    "yarn", "string", "twine", "wire", "cable", "hawser", "chain", "strap", "belt", "girdle",
    "sash", "scarf", "shawl", "cloak", "cape", "mantle", "robe", "gown", "dress", "frock", "skirt",
    "kirtle", "apron", "smock", "shirt", "blouse", "vest", "waistcoat", "doublet", "jerkin",
    "tunic", "coat", "jacket", "cloak", "hood", "cowl", "cap", "hat", "bonnet", "helm", "helmet",
    "casque", "morion", "crest", "visor", "mask", "veil", "wimple", "coif", "kerchief", "turban",
    "crown", "diadem", "tiara", "coronet", "wreath", "garland", "chaplet", "fillet", "mitre",
    "miter", "shoe", "boot", "sandal", "slipper", "clog", "sabot", "hose", "stocking", "sock",
    "glove", "gauntlet", "mitten", "muff", "sleeve", "cuff", "collar", "ruff", "frill", "pleat",
    "hem", "seam", "stitch", "button", "buckle", "clasp", "brooch", "pin", "badge", "medal",
    "emblem", "crest", "arms", "shield", "buckler", "targe", "aegis", "mail", "armour", "armor",
    "cuirass", "breastplate", "greave", "sword", "blade", "brand", "falchion", "scimitar", "sabre",
    "saber", "rapier", "foil", "dagger", "dirk", "poniard", "stiletto", "knife", "axe", "hatchet",
    "halberd", "bill", "pike", "spear", "lance", "javelin", "dart", "arrow", "shaft", "bolt",
    "quarrel", "bow", "longbow", "crossbow", "sling", "club", "mace", "flail", "hammer", "maul",
    "whip", "scourge", "lash", "rod", "staff", "wand", "sceptre", "scepter", "crook", "crutch",
    "cane", "stick", "pole", "stake", "post", "pillar", "column", "obelisk", "monument", "statue",
    "image", "idol", "effigy", "figure", "form", "shape", "frame", "mould", "mold", "cast",
    "model", "pattern", "design", "plan", "chart", "map", "globe", "sphere", "orb", "disk", "disc",
    "wheel", "spoke", "hub", "rim", "axle", "shaft", "lever", "pulley", "crane", "winch", "windlass",
    "capstan", "screw", "wedge", "spring", "cog", "gear", "valve", "piston", "pump", "siphon",
    "funnel", "sieve", "strainer", "filter", "press", "vice", "vise", "clamp", "anvil", "forge",
    "furnace", "kiln", "oven", "stove", "hearth", "chimney", "bellows", "tongs", "pincers", "pliers",
    "shears", "scissors", "chisel", "gouge", "plane", "saw", "file", "rasp", "awl", "gimlet",
    "auger", "drill", "brace", "bit", "nail", "tack", "brad", "rivet", "bolt", "nut", "washer",
    "hinge", "hasp", "staple", "latch", "catch", "lock", "key", "padlock", "chain", "hook", "eye",
    "ring", "loop", "clasp", "pin", "peg", "plug", "bung", "cork", "stopper", "lid", "cover",
    "cap", "top", "bottom", "base", "foot", "head", "crown", "tip", "point", "edge", "blade",
    "back", "side", "face", "front", "rear", "end", "middle", "centre", "center", "core", "heart",
    "kernel", "pith", "marrow", "soul", "spirit", "essence", "substance", "matter", "stuff",
    "material", "element", "atom", "particle", "grain", "speck", "mote", "crumb", "scrap", "shred",
    "strip", "slice", "piece", "bit", "part", "portion", "share", "lot", "parcel", "bundle",
    "packet", "pack", "bale", "sheaf", "stack", "pile", "heap", "mound", "mass", "lump", "clod",
    "clump", "cluster", "bunch", "tuft", "wisp", "lock", "tress", "braid", "plait", "curl", "ringlet",
    "wave", "crest", "plume", "feather", "quill", "down", "fluff", "fuzz", "nap", "pile", "bristle",
    "hair", "fur", "wool", "fleece", "mane", "tail", "beard", "whisker", "moustache", "mustache",
    "brow", "eyebrow", "eyelash", "eyelid", "eye", "pupil", "iris", "cheek", "chin", "jaw", "lip",
    "mouth", "tongue", "tooth", "teeth", "gum", "palate", "throat", "gullet", "windpipe", "neck",
    "nape", "shoulder", "arm", "elbow", "wrist", "hand", "palm", "fist", "finger", "thumb", "knuckle",
    "nail", "claw", "talon", "paw", "hoof", "foot", "heel", "sole", "instep", "ankle", "shin",
    "calf", "knee", "thigh", "hip", "haunch", "flank", "loin", "waist", "belly", "stomach", "bosom",
    "breast", "chest", "rib", "spine", "backbone", "vertebra", "pelvis", "skull", "cranium", "brain",
    "nerve", "vein", "artery", "pulse", "blood", "flesh", "muscle", "sinew", "tendon", "ligament",
    "cartilage", "gristle", "bone", "joint", "marrow", "skin", "hide", "pelt", "scale", "shell",
    "carapace", "horn", "antler", "tusk", "fang", "venom", "poison", "gall", "bile", "sweat",
    "tear", "tears", "spit", "saliva", "mucus", "phlegm", "breath", "sigh", "gasp", "pant", "wheeze",
    "cough", "sneeze", "yawn", "hiccup", "snore", "groan", "moan", "wail", "howl", "yell", "scream",
    "shriek", "screech", "squeal", "squeak", "squawk", "croak", "caw", "coo", "chirp", "twitter",
    "warble", "trill", "carol", "hum", "buzz", "drone", "purr", "growl", "snarl", "bark", "bay",
    "yelp", "whine", "whimper", "bleat", "baa", "moo", "low", "bellow", "roar", "neigh", "whinny",
    "bray", "grunt", "oink", "squeal", "hiss", "spit", "mew", "miaow", "meow", "chatter", "gibber",
    "babble", "prattle", "mutter", "murmur", "whisper", "mumble", "stammer", "stutter", "lisp",
    "drawl", "chant", "intone", "recite", "declaim", "orate", "preach", "lecture", "sermon",
    "speech", "address", "harangue", "discourse", "dialogue", "conversation", "talk", "chat",
    "gossip", "rumour", "rumor", "report", "news", "tidings", "tale", "story", "yarn", "fable",
    "myth", "legend", "saga", "epic", "ballad", "lay", "lyric", "ode", "elegy", "sonnet", "hymn",
    "psalm", "carol", "anthem", "dirge", "requiem", "lament", "plaint", "ditty", "chanson",
    "madrigal", "roundelay", "catch", "glee", "chorus", "refrain", "burden", "verse", "stanza",
    "strophe", "couplet", "triplet", "quatrain", "line", "measure", "metre", "meter", "rhythm",
    "cadence", "rhyme", "rime", "chime", "accent", "stress", "beat", "pulse", "tempo", "time",
    "pace", "step", "tread", "stride", "gait", "march", "dance", "waltz", "reel", "jig", "polka",
    "minuet", "gavotte", "saraband", "pavan", "gallop", "canter", "trot", "amble", "walk", "run",
    "race", "sprint", "dash", "rush", "charge", "assault", "attack", "onset", "onslaught", "siege",
    "storm", "battle", "fight", "combat", "duel", "joust", "tourney", "tilt", "fray", "brawl",
    "skirmish", "clash", "conflict", "strife", "struggle", "contest", "match", "bout", "round",
    "game", "sport", "play", "pastime", "frolic", "romp", "prank", "trick", "jest", "joke", "quip",
    "pun", "riddle", "puzzle", "enigma", "mystery", "secret", "clue", "hint", "sign", "token",
    "omen", "portent", "augury", "presage", "prophecy", "oracle", "vision", "dream", "trance",
    "reverie", "fancy", "fantasy", "illusion", "delusion", "mirage", "phantom", "spectre", "specter",
    "ghost", "wraith", "shade", "shadow", "apparition", "goblin", "elf", "fairy", "sprite", "pixie",
    "imp", "gnome", "dwarf", "troll", "ogre", "giant", "titan", "demon", "devil", "fiend", "angel",
    "seraph", "cherub", "archangel", "saint", "martyr", "prophet", "apostle", "disciple", "hermit",
    "anchorite", "pilgrim", "palmer", "crusader", "templar", "paladin", "champion", "hero", "heroine",
    "victor", "conqueror", "vanquisher", "captor", "warden", "jailer", "gaoler", "keeper", "watcher",
    "eggs", "birds", "wings", "feathers", "nests", "plumes",  # plurals handled via singular base lemma
} - set(HIGH_RISK_HOMOGRAPHS.keys()) - {"quail", "stork", "caw", "coo", "chirp", "twitter", "warble", "trill", "carol", "croak", "screech", "squawk", "feather", "plume", "quill", "talon", "claw", "beak", "bill", "wing", "nest", "egg", "brood", "cage", "net", "snare", "lure", "roost", "flock", "flight", "pinion"}


def load_wordnet(nltk_data_dir: Path):
    os.environ["NLTK_DATA"] = str(nltk_data_dir)
    import nltk

    if str(nltk_data_dir) not in nltk.data.path:
        nltk.data.path.insert(0, str(nltk_data_dir))
    from nltk.corpus import wordnet as wn

    return wn


def generate_variants(lemma: str, pos: str) -> list[tuple[str, str]]:
    """Controlled deterministic inflectional & possessive variants (never unrestricted fuzzy matching)."""
    low = lemma.casefold().strip()
    out: list[tuple[str, str]] = [(low, "base")]
    if "-" in low:
        out.append((low.replace("-", " "), "space_variant"))
    elif " " in low and len(low.split()) == 2:
        out.append((low.replace(" ", "-"), "hyphen_variant"))
    if " " in low:
        parts = low.split()
        if pos.startswith("n") or pos == "phrase":
            last = parts[-1]
            if not last.endswith("s"):
                pl = last + ("es" if last.endswith(("sh", "ch", "x", "z")) else ("ies" if last.endswith("y") and len(last) > 2 and last[-2] not in "aeiou" else "s"))
                out.append((" ".join(parts[:-1] + [pl]), "plural_phrase"))
    else:
        if pos.startswith("n"):
            if low == "goose":
                pl = "geese"
            elif low.endswith(("s", "sh", "ch", "x", "z")):
                pl = low + "es"
            elif low.endswith("y") and len(low) > 2 and low[-2] not in "aeiou":
                pl = low[:-1] + "ies"
            else:
                pl = low + "s"
            out.append((pl, "plural"))
            out.append((low + "'s", "possessive_sg"))
            if not pl.endswith("s"):
                out.append((pl + "'s", "possessive_pl"))
        elif pos.startswith("v"):
            if low.endswith("e"):
                out.extend([(low + "s", "3sg"), (low + "d", "past"), (low[:-1] + "ing", "participle")])
            elif low.endswith("y") and len(low) > 2 and low[-2] not in "aeiou":
                out.extend([(low[:-1] + "ies", "3sg"), (low[:-1] + "ied", "past"), (low + "ing", "participle")])
            else:
                out.extend([(low + "s", "3sg"), (low + "ed", "past"), (low + "ing", "participle")])
        archaic_map = {
            "wing": [("winged", "derived_adj"), ("wing'd", "archaic_adj")],
            "feather": [("feathered", "derived_adj"), ("feather'd", "archaic_adj")],
            "plume": [("plumed", "derived_adj"), ("plum'd", "archaic_adj")],
            "fledge": [("fledged", "derived_adj"), ("unfledged", "derived_adj")],
            "birdsong": [("bird song", "space_variant"), ("bird-song", "hyphen_variant"), ("bird's song", "poss_variant"), ("birds' song", "poss_pl_variant")],
            "nest": [("nesting", "participle"), ("nested", "past"), ("nestle", "related_v"), ("nestled", "related_v")],
        }
        if low in archaic_map:
            out.extend(archaic_map[low])

    seen = set()
    uniq = []
    for f, vt in out:
        if f and f not in seen:
            seen.add(f)
            uniq.append((f, vt))
    return uniq


def load_llm_outputs(db_path: Path, run_id: str, valid_domains: set[str]) -> tuple[list[dict], dict[str, dict], dict[str, dict]]:
    gen_rows: list[dict] = []
    triage_map: dict[str, dict] = {}
    context_map: dict[str, dict] = {}
    if not db_path.exists():
        return gen_rows, triage_map, context_map
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT job_id, job_type, payload_json, result_json FROM jobs WHERE run_id=? AND status='succeeded'",
        (run_id,),
    ).fetchall()
    conn.close()

    for r in rows:
        jtype = r["job_type"]
        payload = json.loads(r["payload_json"])
        res = json.loads(r["result_json"])
        if jtype == "GENERATE":
            for c in res.get("candidates", []):
                form = str(c.get("form") or c.get("lemma") or "").strip()
                if not form:
                    continue
                raw_doms = [str(d).strip() for d in (c.get("domains") or []) if str(d).strip() in valid_domains]
                if not raw_doms:
                    raw_doms = [payload["domain_id"]] if payload["domain_id"] in valid_domains else ["OTHER"]
                gen_rows.append(
                    {
                        "job_id": r["job_id"],
                        "normalized_form": form.casefold(),
                        "lemma": str(c.get("lemma") or form).strip(),
                        "pos": str(c.get("pos") or "n").strip().lower()[:10],
                        "avian_sense": str(c.get("avian_sense") or ""),
                        "association_class": str(c.get("association_class") or "D"),
                        "domains": "|".join(raw_doms),
                        "competing_senses": str(c.get("competing_non_avian_senses") or ""),
                        "suggested_policy": str(c.get("suggested_policy") or "standalone_weak"),
                    }
                )
        elif jtype == "TRIAGE":
            cmap = {c["candidate_id"]: c for c in payload["candidates"]}
            for d in res.get("decisions", []):
                cid = d["candidate_id"]
                if cid in cmap:
                    nf = cmap[cid]["normalized_form"]
                    triage_map[nf] = {**d, "job_id": r["job_id"]}
        elif jtype == "CONTEXT":
            term = str(payload["candidate_term"]).casefold()
            decs = res.get("decisions", [])
            n_sup = sum(1 for d in decs if d["status"] == "supports")
            n_not = sum(1 for d in decs if d["status"] == "does_not_support")
            n_unc = sum(1 for d in decs if d["status"] == "uncertain")
            context_map[term] = {
                "job_id": r["job_id"],
                "n_passages": len(decs),
                "n_supports": n_sup,
                "n_does_not_support": n_not,
                "n_uncertain": n_unc,
                "support_rate": round(n_sup / max(1, len(decs)), 3),
            }
    return gen_rows, triage_map, context_map


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 06: Merge all 4 discovery methods into normalized governance tables")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--llm-run-id", default="wp22_llm_v2")
    args = ap.parse_args()

    cfg = load_config(args.config)
    work_dir = resolve_path(cfg["paths"]["work_dir"])
    disc_dir = resolve_path(cfg["paths"]["discovery_dir"])
    cfg_dir = resolve_path(cfg["paths"]["config_dir"])
    tables_dir = work_dir / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)

    dom_cfg = yaml.safe_load((cfg_dir / "semantic_domains.yaml").read_text(encoding="utf-8"))
    valid_domains = set(dom_cfg["semantic_domains"].keys())

    # Load offline WordNet 3.0 to screen polysemy across EVERY candidate (not only Method B!)
    wn = load_wordnet(resolve_path(cfg["resources"]["nltk_data_dir"]))
    bird_root = wn.synset("bird.n.01")
    avian_synset_names = {bird_root.name()} | {s.name() for s in bird_root.closure(lambda x: x.hyponyms())}

    # Load all discovery sources
    p0_df = pd.read_csv(cfg_dir / "seed_senses.csv").fillna("")
    a_df = pd.read_parquet(work_dir / "candidates_method_a_dictionaries.parquet")
    b_df = pd.read_parquet(work_dir / "candidates_method_b_wordnet.parquet")
    # Also add curated avian synsets from Method B to avian_synset_names so avian anatomy/song synsets aren't flagged as non-avian
    avian_synset_names |= set(b_df["synset"].astype(str))

    gen_rows, triage_map, context_map = load_llm_outputs(
        resolve_path(cfg["paths"]["inference_db"]), args.llm_run_id, valid_domains
    )

    vocab_df = pd.read_parquet(disc_dir / "a_discovery_vocab.parquet")
    disc_vocab_counts = dict(zip(vocab_df["token_key"].astype(str), vocab_df["total_count"].astype(int)))
    disc_vocab_poems = dict(zip(vocab_df["token_key"].astype(str), vocab_df["poem_count"].astype(int)))

    colloc_df = pd.read_parquet(disc_dir / "collocations_a_discovery.parquet")
    colloc_map = {str(r.token_key): r for r in colloc_df.itertuples(index=False)}
    emb_df = pd.read_parquet(disc_dir / "embedding_neighbors_aggregated.parquet")
    emb_map = {str(r.neighbor_form): r for r in emb_df.itertuples(index=False)}

    cand_pool: dict[str, dict] = {}
    provenance_rows: list[dict] = []
    evidence_rows: list[dict] = []

    def canon_form(raw: str) -> str:
        s = normalize_key(str(raw)).strip()
        if s.startswith("-") or s.endswith("-"):
            return s  # preserved so guard rejects trailing/leading hyphen OCR fragments
        # Collapse hyphenated 2-word compounds to space-normalized key so 'humming-bird' and 'humming bird' merge into 1 sense
        return re.sub(r"\s+", " ", s.replace("-", " ")).strip()

    def ensure_cand(nf: str, lemma: str, pos: str, cls: str, dom: str, desc: str) -> dict:
        clean_dom = dom if dom in valid_domains else "OTHER"
        if nf not in cand_pool:
            cand_pool[nf] = {
                "normalized_form": nf,
                "lemma": lemma,
                "pos": pos or "n",
                "association_class": cls or "D",
                "domains": {clean_dom},
                "sense_description": desc,
                "methods": set(),
                "sources": set(),
                "lineage_groups": set(),
                "has_p0": False,
                "has_historical_dict": False,
                "has_gcide_ornith": False,
                "has_specialist_bird_book": False,
                "has_p2_historical": False,
                "has_wordnet": False,
                "has_wordnet_bird_hyponym": False,
                "has_ioc": False,
                "has_llm_gen": False,
                "has_corpus_signal": False,
                "p0_policy": "",
                "p0_ctx": "",
            }
        else:
            cand_pool[nf]["domains"].add(clean_dom)
            if not cand_pool[nf]["sense_description"] and desc:
                cand_pool[nf]["sense_description"] = desc
        return cand_pool[nf]

    # 1. P0 seed senses
    for r in p0_df.itertuples(index=False):
        nf = normalize_key(str(r.lemma))
        c = ensure_cand(nf, str(r.lemma), str(r.pos), str(r.association_class), str(r.domains), str(r.sense_description))
        c["has_p0"] = True
        c["p0_policy"] = str(r.proposed_match_policy)
        c["p0_ctx"] = str(r.context_rule_id)
        c["methods"].add("P0_seed")
        c["sources"].add("P0_motif_expansion_lexicon")
        provenance_rows.append({"candidate_form": nf, "method": "P0_seed", "source_id": "P0_motif_expansion_lexicon", "detail": str(r.seed_sense_id)})
        evidence_rows.append({
            "candidate_form": nf, "source_id": "P0_motif_expansion_lexicon", "locator": str(r.seed_sense_id),
            "attested_sense": str(r.sense_description)[:200], "source_date": "legacy_v1.0", "support_type": "seed_curated",
        })

    # 2. Method A (dictionaries + IOC)
    for r in a_df.itertuples(index=False):
        raw_nf = normalize_key(str(r.normalized_form)).strip()
        if raw_nf.startswith("-") or raw_nf.endswith("-"):
            continue
        nf = canon_form(raw_nf)
        if len(nf) < 2 or len(nf) > 42:
            continue
        sid = str(r.source_id)
        c = ensure_cand(nf, str(r.headword), str(r.pos), str(r.proposed_class), str(r.proposed_domain), str(r.gloss_snippet))
        c["methods"].add("dictionary")
        c["sources"].add(sid)
        c["lineage_groups"].add(str(r.shared_lineage_group))
        if sid == "IOC_15.1":
            c["has_ioc"] = True
        elif sid in ("Newton_1893-1896", "Swainson_1886"):
            c["has_specialist_bird_book"] = True
            c["has_historical_dict"] = True
        elif sid == "GCIDE_0.54":
            if str(r.historical_status) == "historically_documented":
                c["has_historical_dict"] = True
            if "ornith" in str(r.field_label).casefold() or str(r.relation_type) == "denotes_bird":
                c["has_gcide_ornith"] = True
                if str(r.proposed_class) == "A":
                    c["association_class"] = "A"
        else:
            c["has_p2_historical"] = True
            c["has_historical_dict"] = True
        provenance_rows.append({"candidate_form": nf, "method": "dictionary", "source_id": sid, "detail": f"{r.anchor_tier}:{r.relation_type}"})
        if sid != "IOC_15.1" or nf in disc_vocab_counts:
            evidence_rows.append({
                "candidate_form": nf, "source_id": sid, "locator": str(r.evidence_locator),
                "attested_sense": str(r.gloss_snippet)[:200], "source_date": str(r.source_date), "support_type": str(r.anchor_tier),
            })

    # 3. Method B (WordNet 3.0)
    for r in b_df.itertuples(index=False):
        raw_nf = normalize_key(str(r.normalized_form)).strip()
        if raw_nf.startswith("-") or raw_nf.endswith("-"):
            continue
        nf = canon_form(raw_nf)
        if len(nf) < 2 or len(nf) > 42:
            continue
        c = ensure_cand(nf, str(r.candidate_form), str(r.pos), str(r.proposed_class), str(r.proposed_domain), str(r.gloss))
        c["methods"].add("semantic_network")
        c["sources"].add("WordNet_3.0")
        c["has_wordnet"] = True
        if str(r.relation) in ("root", "hyponym"):
            c["has_wordnet_bird_hyponym"] = True
            c["association_class"] = "A"
        provenance_rows.append({"candidate_form": nf, "method": "semantic_network", "source_id": "WordNet_3.0", "detail": f"{r.relation}:{r.synset}"})
        evidence_rows.append({
            "candidate_form": nf, "source_id": "WordNet_3.0", "locator": f"{r.synset}|{r.sense_key}",
            "attested_sense": str(r.gloss)[:200], "source_date": "WordNet_3.0", "support_type": str(r.relation),
        })

    # 4. Method C (LLM GENERATE)
    for g in gen_rows:
        raw_nf = normalize_key(g["normalized_form"]).strip()
        if raw_nf.startswith("-") or raw_nf.endswith("-"):
            continue
        nf = canon_form(raw_nf)
        if len(nf) < 2 or len(nf) > 42:
            continue
        dom0 = g["domains"].split("|")[0]
        c = ensure_cand(nf, g["lemma"], g["pos"], g["association_class"], dom0, g["avian_sense"])
        c["methods"].add("local_llm")
        c["sources"].add("Qwen2.5_14B_GENERATE")
        c["has_llm_gen"] = True
        provenance_rows.append({"candidate_form": nf, "method": "local_llm", "source_id": "Qwen2.5_14B_GENERATE", "detail": f"job:{g['job_id'][:10]}|{g['suggested_policy']}"})

    # 5. Method D (Corpus collocations + embeddings)
    for tok, r in colloc_map.items():
        if tok in cand_pool:
            cand_pool[tok]["methods"].add("corpus")
            cand_pool[tok]["has_corpus_signal"] = True
            provenance_rows.append({"candidate_form": tok, "method": "corpus", "source_id": "A_discovery_collocations", "detail": f"pmi={r.pmi}|win={r.in_window_count}|auth={r.window_author_count}"})
    for tok, r in emb_map.items():
        if tok in cand_pool:
            cand_pool[tok]["methods"].add("corpus")
            cand_pool[tok]["has_corpus_signal"] = True
            provenance_rows.append({"candidate_form": tok, "method": "corpus", "source_id": "A_discovery_embeddings", "detail": f"sim={r.max_similarity}|anchors={r.n_anchors}"})

    # 5b. Curated Class E multiword cultural/idiomatic phrase candidates (WP0/WP2.2/WP3 handoff; historical status deferred)
    curated_e_phrases = [
        ("night owl", "Human-directed or nocturnal-bird phrase candidate (WP0/WP3 audit target; S09)"),
        ("morning lark", "Human-directed or dawn-songbird phrase candidate (WP0/WP3 audit target)"),
        ("swan song", "Final creative utterance or farewell phrase candidate (WP3 deferred)"),
        ("wild goose chase", "Futile pursuit phrase candidate (WP3 deferred)"),
        ("bird of passage", "Transient traveller or migratory bird phrase candidate (WP3 deferred)"),
        ("bird of prey", "Raptor or predatory figure phrase candidate (WP3 deferred)"),
        ("bird of paradise", "Exotic bird or poetic figure phrase candidate (WP3 deferred)"),
        ("early bird", "Early riser phrase candidate (WP3 deferred)"),
        ("birds of a feather", "Like-minded companions proverb candidate (WP3 deferred)"),
        ("eagle-eyed", "Keen-sighted avian epithet candidate (WP3 deferred)"),
        ("hawk-eyed", "Keen-sighted avian epithet candidate (WP3 deferred)"),
        ("as the crow flies", "Direct-line distance idiom candidate (WP3 deferred)"),
        ("white feather", "Cowardice emblem phrase candidate (WP3 deferred)"),
        ("nest egg", "Reserve savings or literal nest egg phrase candidate (WP3 deferred)"),
        ("take wing", "Depart or begin flight phrase candidate (WP3 deferred)"),
        ("under one's wing", "Protection/shelter phrase candidate (WP3 deferred)"),
        ("halcyon days", "Calm/peaceful period phrase candidate (WP3 deferred)"),
        ("black swan", "Rare anomaly or literal bird phrase candidate (WP3 deferred)"),
        ("ugly duckling", "Unpromising youth phrase candidate (WP3 deferred)"),
        ("caged bird", "Confinement/liberty phrase candidate (WP3 deferred)"),
        ("carrier pigeon", "Messenger bird phrase candidate (WP3 deferred)"),
        ("free as a bird", "Liberty simile candidate (WP3 deferred)"),
        ("happy as a lark", "Cheerfulness simile candidate (WP3 deferred)"),
    ]
    for ph, desc in curated_e_phrases:
        nf = canon_form(ph)
        c = ensure_cand(nf, ph, "phrase", "E", "CULTURAL_EXPRESSION", desc)
        c["association_class"] = "E"
        c["domains"].add("CULTURAL_EXPRESSION")
        c["has_p0"] = True
        c["p0_policy"] = "phrase_only"
        c["p0_ctx"] = ""
        c["methods"].add("P0_seed")
        c["sources"].add("WP0_WP22_E_phrase_candidates")
        provenance_rows.append({"candidate_form": nf, "method": "P0_seed", "source_id": "WP0_WP22_E_phrase_candidates", "detail": "curated_E_phrase"})
        evidence_rows.append({
            "candidate_form": nf, "source_id": "WP0_WP22_E_phrase_candidates", "locator": f"curated_E:{nf}",
            "attested_sense": desc, "source_date": "deferred_to_WP3", "support_type": "wp3_candidate_phrase",
        })

    # Governed admission with FULL WordNet 3.0 polysemy screening across EVERY candidate
    senses_rows = []
    variants_rows = []
    rules_rows = []
    provisional_rows = []
    rejected_rows = []
    decisions_rows = []

    sense_seq = 0
    var_seq = 0
    rule_seq = 0
    now = utc_now_iso()

    for nf in sorted(cand_pool.keys()):
        c = cand_pool[nf]
        tok_count = disc_vocab_counts.get(nf, 0)
        poem_count = disc_vocab_poems.get(nf, 0)
        is_multiword = (" " in nf) or ("-" in nf)
        triage = triage_map.get(nf)
        ctx_eval = context_map.get(nf)

        # Reject Roman numerals, digits, trailing/leading hyphen OCR fragments, too-short tokens, and explicit non-avian collisions
        if (
            nf in REJECT_NON_AVIAN_COLLISIONS
            or nf.startswith("-")
            or nf.endswith("-")
            or len(nf) < 3
            or any(ch.isdigit() for ch in nf)
            or (not is_multiword and ROMAN_NUMERAL_RE.match(nf))
            or (is_multiword and not c["has_p0"] and (set(nf.split()) & OCR_BAD_PHRASE_WORDS))
        ):
            rejected_rows.append({
                "candidate_form": nf, "methods": "|".join(sorted(c["methods"])),
                "reason_code": "generic_non_avian_or_roman_numeral", "a_discovery_count": tok_count,
            })
            decisions_rows.append({
                "candidate_form": nf, "final_status": "rejected", "reason_code": "generic_non_avian_or_roman_numeral",
                "actor": "wp22_governance_v1", "date": now,
            })
            continue

        # FULL WordNet 3.0 polysemy check on EVERY candidate string (fixes Method A stealth homographs!)
        wn_all = wn.synsets(nf.replace(" ", "_"))
        wn_avian = [s for s in wn_all if s.name() in avian_synset_names]
        wn_non_avian = [s for s in wn_all if s.name() not in avian_synset_names]
        n_non_avian_wn = len(wn_non_avian)

        # Historical status tracked independently
        if c["has_historical_dict"]:
            hist_status = "historically_documented"
        elif c["has_wordnet"] or c["has_ioc"]:
            hist_status = "modern_only_evidence"
        elif c["has_corpus_signal"]:
            hist_status = "corpus_context_supported"
        else:
            hist_status = "unverified"

        has_documented_lex = c["has_p0"] or c["has_historical_dict"] or c["has_wordnet"]
        in_discovery = tok_count > 0

        # §4.3: LLM-only proposals -> PROVISIONAL; IOC-only absent from discovery -> PROVISIONAL
        if not has_documented_lex:
            if not (c["has_ioc"] and in_discovery):
                reason = "llm_only_provisional" if c["has_llm_gen"] and not c["has_ioc"] else "ioc_modern_only_absent_in_discovery"
                provisional_rows.append({
                    "candidate_form": nf, "lemma": c["lemma"], "association_class": c["association_class"],
                    "domains": "|".join(sorted(c["domains"])), "methods": "|".join(sorted(c["methods"])),
                    "historical_status": hist_status, "a_discovery_count": tok_count, "reason": reason,
                })
                decisions_rows.append({"candidate_form": nf, "final_status": "provisional", "reason_code": reason, "actor": "wp22_governance_v1", "date": now})
                continue

        # Park Latin scientific binomials (e.g. "Bartramia longicauda", "Dendroica petechia") as provisional per §5.1
        if LATIN_BINOMIAL_RE.match(str(c["lemma"]).strip()) and not c["has_p0"] and not in_discovery:
            provisional_rows.append({
                "candidate_form": nf, "lemma": c["lemma"], "association_class": c["association_class"],
                "domains": "|".join(sorted(c["domains"])), "methods": "|".join(sorted(c["methods"])),
                "historical_status": hist_status, "a_discovery_count": tok_count, "reason": "latin_scientific_binomial_parked",
            })
            continue

        # Park anatomical/OCR multiword headings that are not English bird phrases
        if is_multiword and (set(nf.split()) & NON_BIRD_HEADING_TOKENS) and not c["has_p0"]:
            provisional_rows.append({
                "candidate_form": nf, "lemma": c["lemma"], "association_class": c["association_class"],
                "domains": "|".join(sorted(c["domains"])), "methods": "|".join(sorted(c["methods"])),
                "historical_status": hist_status, "a_discovery_count": tok_count, "reason": "anatomical_or_ocr_multiword_parked",
            })
            continue

        # Guard against raw Newton/Swainson OCR headings that are common non-avian words with zero avian WordNet/GCIDE-ornith/P0 support
        only_ocr_book = (
            c["has_specialist_bird_book"]
            and not c["has_p0"]
            and not c["has_wordnet"]
            and not c["has_gcide_ornith"]
            and not c["has_p2_historical"]
        )
        if only_ocr_book and (n_non_avian_wn > 0 or (not is_multiword and len(nf) <= 4)):
            provisional_rows.append({
                "candidate_form": nf, "lemma": c["lemma"], "association_class": c["association_class"],
                "domains": "|".join(sorted(c["domains"])), "methods": "|".join(sorted(c["methods"])),
                "historical_status": hist_status, "a_discovery_count": tok_count, "reason": "uncorroborated_ocr_heading_with_non_avian_sense",
            })
            continue

        # Park Class C/D/E single words absent from discovery & WordNet
        if not c["has_p0"] and not c["has_wordnet"] and not in_discovery and c["association_class"] in ("C", "D", "E") and not is_multiword:
            provisional_rows.append({
                "candidate_form": nf, "lemma": c["lemma"], "association_class": c["association_class"],
                "domains": "|".join(sorted(c["domains"])), "methods": "|".join(sorted(c["methods"])),
                "historical_status": hist_status, "a_discovery_count": tok_count, "reason": "non_direct_absent_in_discovery_parked",
            })
            continue

        # Reject candidates explicitly marked does_not_support by LLM TRIAGE (unless vetted P0/WordNet bird hyponym)
        if triage and triage["source_support"] == "does_not_support" and not c["has_p0"] and not c["has_wordnet_bird_hyponym"]:
            rejected_rows.append({
                "candidate_form": nf, "methods": "|".join(sorted(c["methods"])),
                "reason_code": f"triage_not_supported:{triage['review_reason'][:80]}", "a_discovery_count": tok_count,
            })
            decisions_rows.append({"candidate_form": nf, "final_status": "rejected", "reason_code": "triage_does_not_support", "actor": "wp22_governance_v1+llm_triage", "date": now})
            continue

        # Park non-avian-WordNet GCIDE terms whose WordNet senses are purely non-avian (e.g., beard, armed, pillow, tyrant, mantle)
        if (
            not c["has_p0"]
            and not c["has_wordnet"]
            and not c["has_p2_historical"]
            and not is_multiword
            and n_non_avian_wn > 0
            and len(wn_avian) == 0
            and nf not in HIGH_RISK_HOMOGRAPHS
        ):
            provisional_rows.append({
                "candidate_form": nf, "lemma": c["lemma"], "association_class": c["association_class"],
                "domains": "|".join(sorted(c["domains"])), "methods": "|".join(sorted(c["methods"])),
                "historical_status": hist_status, "a_discovery_count": tok_count, "reason": "purely_non_avian_in_wordnet_parked",
            })
            continue

        # Park Class D broad words without strong provenance
        if c["association_class"] == "D" and not c["has_p0"] and not c["has_p2_historical"] and nf not in HIGH_RISK_HOMOGRAPHS:
            if not (c["has_wordnet"] and n_non_avian_wn == 0):
                provisional_rows.append({
                    "candidate_form": nf, "lemma": c["lemma"], "association_class": c["association_class"],
                    "domains": "|".join(sorted(c["domains"])), "methods": "|".join(sorted(c["methods"])),
                    "historical_status": hist_status, "a_discovery_count": tok_count, "reason": "class_D_broad_association_parked",
                })
                continue

        # Governed match policy & clear/weak strength assignment
        ambig_flag = (n_non_avian_wn > 0) or (nf in HIGH_RISK_HOMOGRAPHS)
        if nf in HIGH_RISK_HOMOGRAPHS:
            match_policy, ctx_rule = HIGH_RISK_HOMOGRAPHS[nf]
        elif c["has_p0"] and c["p0_policy"]:
            match_policy, ctx_rule = c["p0_policy"], c["p0_ctx"]
        elif is_multiword:
            if c["association_class"] == "A" and n_non_avian_wn == 0:
                match_policy, ctx_rule = "phrase_only", ""
            elif c["association_class"] == "E":
                match_policy, ctx_rule = "phrase_only", ""
            else:
                match_policy, ctx_rule = "phrase_only", "CTX_AVIAN_NEARBY_12"
        elif c["association_class"] == "A":
            # STRICT clear-stratum gate: standalone_strong ONLY when ZERO non-avian WordNet senses AND corroborated bird taxon
            if (
                n_non_avian_wn == 0
                and len(nf) >= 4
                and (c["has_wordnet_bird_hyponym"] or c["has_p2_historical"] or (c["has_gcide_ornith"] and c["has_specialist_bird_book"]))
                and not (tok_count > 40 and not c["has_wordnet_bird_hyponym"] and not c["has_p2_historical"])
            ):
                match_policy, ctx_rule = "standalone_strong", ""
            elif n_non_avian_wn <= 2:
                match_policy, ctx_rule = "standalone_weak", "CTX_AVIAN_NEARBY_12"
            else:
                match_policy, ctx_rule = "context_required", "CTX_AVIAN_NEARBY_12"
        elif c["association_class"] == "B":
            if n_non_avian_wn == 0 and len(nf) >= 5 and (c["has_wordnet"] or c["has_p2_historical"]) and tok_count <= 80:
                match_policy, ctx_rule = "standalone_strong", ""
            elif n_non_avian_wn <= 2:
                match_policy, ctx_rule = "standalone_weak", "CTX_AVIAN_NEARBY_12"
            else:
                match_policy, ctx_rule = "context_required", "CTX_AVIAN_NEARBY_12"
        elif c["association_class"] == "C":
            match_policy, ctx_rule = "context_required", "CTX_AVIAN_SAME_STANZA"
        else:
            match_policy, ctx_rule = "context_required", "CTX_AVIAN_NEARBY_12"

        # Tighten policy if LLM TRIAGE recommended context_required/manual_only on a non-P0 term
        if triage and not c["has_p0"] and not c["has_wordnet_bird_hyponym"]:
            if triage["recommended_policy"] == "context_required" and match_policy in ("standalone_strong", "standalone_weak"):
                match_policy = "context_required"
                ctx_rule = ctx_rule or "CTX_AVIAN_NEARBY_12"
            elif triage["recommended_policy"] == "manual_only" and match_policy != "standalone_strong":
                match_policy = "manual_only"

        # Tighten policy if LLM CONTEXT showed low avian support (<40%) on a non-strong term
        if ctx_eval and ctx_eval["n_passages"] >= 3 and ctx_eval["support_rate"] < 0.40 and match_policy == "standalone_weak":
            match_policy = "context_required"
            ctx_rule = ctx_rule or "CTX_AVIAN_NEARBY_12"

        if match_policy == "manual_only":
            provisional_rows.append({
                "candidate_form": nf, "lemma": c["lemma"], "association_class": c["association_class"],
                "domains": "|".join(sorted(c["domains"])), "methods": "|".join(sorted(c["methods"])),
                "historical_status": hist_status, "a_discovery_count": tok_count, "reason": "manual_only_high_ambiguity",
            })
            continue

        # Clear strength strictly for standalone_strong or unambiguous Class A multiword species
        if match_policy == "standalone_strong":
            strength = "clear"
        elif match_policy == "phrase_only" and c["association_class"] == "A" and n_non_avian_wn == 0:
            strength = "clear"
        else:
            strength = "weak"

        sense_seq += 1
        sense_id = f"AVS_{sense_seq:05d}"
        clean_doms = sorted(d for d in c["domains"] if d in valid_domains)
        if len(clean_doms) > 1 and "OTHER" in clean_doms:
            clean_doms.remove("OTHER")
        domains_str = "|".join(clean_doms) if clean_doms else "OTHER"

        senses_rows.append(
            {
                "sense_id": sense_id,
                "lemma": nf,
                "pos": c["pos"],
                "sense_description": c["sense_description"][:220],
                "association_class": c["association_class"],
                "domains": domains_str,
                "ambiguity_flag": bool(ambig_flag),
                "wn_non_avian_senses": n_non_avian_wn,
                "historical_status": hist_status,
                "admission_status": "active",
                "a_discovery_count": tok_count,
                "a_discovery_poems": poem_count,
                "methods": "|".join(sorted(c["methods"])),
                "sources": "|".join(sorted(c["sources"])),
                "review_decision": "admitted_governed_v1",
                "reviewer": "wp22_pipeline_governed",
                "reviewed_at": now,
                "version": cfg["scanner"]["lexicon_version"],
            }
        )
        decisions_rows.append(
            {
                "candidate_form": nf,
                "final_status": "active",
                "reason_code": f"admitted:{match_policy}:{strength}",
                "actor": "wp22_governance_v1",
                "date": now,
            }
        )

        v_list = generate_variants(nf, c["pos"])
        for surf, vtype in v_list:
            tks = [normalize_key(m.group(0)) for m in TOKEN_RE.finditer(surf)]
            if not tks:
                continue
            var_seq += 1
            vid = f"AVV_{var_seq:06d}"
            variants_rows.append(
                {
                    "variant_id": vid,
                    "sense_id": sense_id,
                    "surface_form": surf,
                    "normalized_tokens": " ".join(tks),
                    "variant_type": vtype,
                    "locale": "en",
                    "source_id": sorted(c["sources"])[0],
                    "verified_or_generated": "verified_base" if vtype == "base" else "controlled_inflection",
                }
            )
            rule_seq += 1
            rules_rows.append(
                {
                    "rule_id": f"AVR_{rule_seq:06d}",
                    "variant_id": vid,
                    "sense_id": sense_id,
                    "match_policy": match_policy,
                    "strength": strength,
                    "context_rule_id": ctx_rule,
                    "case_policy": "insensitive",
                    "phrase_boundary_policy": "standard_line_wrap",
                    "active": True,
                    "rule_version": cfg["scanner"]["lexicon_version"],
                }
            )

    senses_df = pd.DataFrame(senses_rows)
    variants_df = pd.DataFrame(variants_rows)
    rules_df = pd.DataFrame(rules_rows)
    prov_df = pd.DataFrame(provenance_rows)
    evid_df = pd.DataFrame(evidence_rows)
    provisional_df = pd.DataFrame(provisional_rows)
    rejected_df = pd.DataFrame(rejected_rows)
    decisions_df = pd.DataFrame(decisions_rows)

    nf_to_sid = dict(zip(senses_df["lemma"], senses_df["sense_id"]))
    evid_df["sense_id"] = evid_df["candidate_form"].map(lambda x: nf_to_sid.get(x, ""))
    evid_df.insert(0, "evidence_id", [f"AVE_{i:06d}" for i in range(1, len(evid_df) + 1)])

    senses_df.to_csv(tables_dir / "avian_senses.csv", index=False)
    variants_df.to_csv(tables_dir / "avian_variants.csv", index=False)
    rules_df.to_csv(tables_dir / "avian_rules.csv", index=False)
    evid_df.to_csv(tables_dir / "avian_evidence.csv", index=False)
    provisional_df.to_csv(tables_dir / "provisional_candidates.csv", index=False)
    rejected_df.to_csv(tables_dir / "rejected_candidates.csv", index=False)
    decisions_df.to_csv(tables_dir / "candidate_decisions.csv", index=False)
    atomic_write_parquet(prov_df, tables_dir / "candidate_provenance.parquet")

    ctx_cfg = yaml.safe_load((cfg_dir / "context_policies.yaml").read_text(encoding="utf-8"))
    atomic_write_json(tables_dir / "avian_context_rules.json", ctx_cfg)

    summary = {
        "stage": "06_merge_candidates",
        "created_at": now,
        "git_commit": git_commit_sha(),
        "active_senses": int(len(senses_df)),
        "active_variants": int(len(variants_df)),
        "active_rules": int(len(rules_df)),
        "clear_rules": int((rules_df["strength"] == "clear").sum()),
        "weak_rules": int((rules_df["strength"] == "weak").sum()),
        "provisional_candidates": int(len(provisional_df)),
        "rejected_candidates": int(len(rejected_df)),
        "evidence_rows": int(len(evid_df)),
        "provenance_rows": int(len(prov_df)),
        "active_by_class": {str(k): int(v) for k, v in senses_df["association_class"].value_counts().sort_index().items()},
        "active_by_historical_status": {str(k): int(v) for k, v in senses_df["historical_status"].value_counts().sort_index().items()},
        "active_by_policy": {str(k): int(v) for k, v in rules_df.drop_duplicates("sense_id")["match_policy"].value_counts().sort_index().items()},
        "active_in_a_discovery": int((senses_df["a_discovery_count"] > 0).sum()),
        "llm_generate_candidates_ingested": len(gen_rows),
        "llm_triage_decisions_ingested": len(triage_map),
        "llm_context_terms_ingested": len(context_map),
    }
    atomic_write_json(work_dir / "checkpoints" / "merge_summary.json", summary)
    print(f"[06_merge_candidates] DONE: {json.dumps(summary, indent=2)}")


if __name__ == "__main__":
    main()
