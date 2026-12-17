import random

SLACK_LOADING_MESSAGES_LIMIT = 10

LOADING_MESSAGES = [
    "Rullar kablar med Över-Under tekniken…",
    "Kånkar scen-podie, sköldpadde-style…",
    "Hashmeckar lite bara…",
    "Väntar på hissen…",
    "Packar caset…",
    "Byter glödlampa…",
    "Finjusterar EQ:n…",
    "Kollar vem det var som ringde på klockan...",
    "Prisförhandlar med Q...",
    "Fastnat i hissen...",
    "Letar efter 42:an...",
    "På väg tillbka från R1...",
    "Tar lite extra ström från uttaget bakom scenen...",
    "Tömmer diskmaskinen...",
    "Hämtar paket i KårX...",
    "Hämtar chirre med dirre...",
    "Riktar fronten...",
    "Glömde dra upp mastern...",
    "Larmar på...",
    "Lämnar ut en hyra...",
    "Äter nattamat...",
    "Letar i kylen efter bågot gott...",
    "Mäter dB nivån i Nya...",
    "Hisar 315... ",
    "Förhandlar muta med proggo...",
    "Toapaus...",
    "Dansa... Pausa...",
    "Fnissar åt inlägg i #skit...",
    "Damsugar på kontoret...",
]


def pick_loading_messages() -> list[str]:
    """Pick a random subset that fits the limit of assistant.threads.setStatus."""
    return random.sample(LOADING_MESSAGES, SLACK_LOADING_MESSAGES_LIMIT)
