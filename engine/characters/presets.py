from dataclasses import dataclass

_STYLES = (
    "skier",
    "guest",
    "fur",
    "gunner",
    "mayor",
    "owner",
    "waiter",
    "baker",
    "driver",
    "flat",
    "bowler",
    "brim",
    "scarf",
    "curl",
    "knit",
    "swept",
    "plain",
    "hood",
)
_EXPRESSIONS = ("neutral", "smile", "surprised", "squint", "determined", "blink", "sad")


@dataclass(frozen=True)
class CharacterSpec:
    name: str
    style: str = "plain"
    skin: str = "#fff5f0"
    body: str = "#287d99"
    clothes: str = "#fff0ca"
    hair: str = "#301c30"
    hat: str = "#246776"
    cheek: str = "#ff8d8b"
    eyes: str = "#251533"
    mouth: str = "#271425"
    ratio: float = 1.05
    band: tuple = (1.01, 1.09)
    expression: str = "smile"

    def __post_init__(self):
        if self.style not in _STYLES or self.expression not in _EXPRESSIONS:
            raise ValueError(f"{self.name}: unknown style or expression")
        if self.ratio <= 0 or not 0 < self.band[0] < self.band[1]:
            raise ValueError("Expected a positive head ratio and a low/high target band")


dew = CharacterSpec("Dew", "curl", "#fffaff", "#207a98", "#ff993f", ratio=1.08, band=(1.04, 1.12))
pip = CharacterSpec(
    "Pip", "knit", "#ffdbad", "#b94634", "#fff2cf", hat="#34898b", ratio=1.07, band=(1.03, 1.11)
)
ren = CharacterSpec(
    "Ren", "swept", "#ffd1a4", "#344d79", "#ffbd4f", hair="#301b2a", ratio=1.06, band=(1.02, 1.10)
)

skier, guest, fur, gunner, mayor, owner, waiter, baker, driver, flat, bowler, brim = [
    CharacterSpec(name, name, expression="neutral") for name in _STYLES[:12]
]

# Channel cast in the house "hood" style: a plain dark head with big white eyes, a hoodie and thick limbs.
# Hoodie = body + hood (hair) colour, drawstrings = hat colour, cheek = neon edge glow. Each character keeps one hoodie colour.
_HEAD = dict(skin="#0d0b12", ratio=1.05, band=(1.01, 1.09))

# Nara: the channel mascot (facts & science). Purple hoodie, gold drawstrings, calm and curious.
nara = CharacterSpec("Nara", "hood", body="#5b2d8e", clothes="#f2b632", hair="#4a2378", hat="#f2b632", cheek="#ffc23d", **_HEAD)
# Bix: the doubter. Teal hoodie, coral strings, deadpan.
bix = CharacterSpec("Bix", "hood", body="#1f8a70", clothes="#ff6f59", hair="#176a56", hat="#ff6f59",
                     expression="neutral", cheek="#ff5fa2", **_HEAD)
# Rook: the rival. Brick red hoodie, charcoal strings, confident.
rook = CharacterSpec("Rook", "hood", body="#b8322a", clothes="#2b2b3a", hair="#8e2620", hat="#e9e4da", cheek="#ff5a3c", **_HEAD)
# Juno and Moss: villagers.
juno = CharacterSpec("Juno", "hood", body="#3d7ad6", clothes="#ffd34d", hair="#2f5fa8", hat="#ffd34d", cheek="#38e1ff", **_HEAD)
moss = CharacterSpec("Moss", "hood", body="#6b8f2a", clothes="#f4e3c1", hair="#56731f", hat="#f4e3c1",
                    expression="neutral", cheek="#a8ff3c", **_HEAD)
