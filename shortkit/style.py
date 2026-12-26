"""Channel identity shared by Blender (3D) and the caption/assembly steps.
Pure python, no dependencies: Blender's python imports this too."""

# --- 3D palette (semantic names used by models & scenes; looks decide shading) ---
PALETTE = {
    "red": "#FF4D4D", "orange": "#FF8C42", "yellow": "#FFD23F", "green": "#2ECC71",
    "teal": "#2EC4B6", "blue": "#3A86FF", "purple": "#8338EC", "pink": "#FF6FB5",
    "white": "#F7F7F2", "paper": "#F4F1E8", "grey": "#8A8D99", "ink": "#14121A",
    "skin": "#F2C5A0", "brown": "#8D5A3B", "sky": "#7FC8F8", "space": "#0B0D21",
}
# backdrop colors to rotate through for pattern interrupts
BACKDROPS = ["#3A86FF", "#FF4D4D", "#FFD23F", "#2EC4B6", "#8338EC", "#FF8C42"]

DEFAULT_LOOK = "studio"      # the channel style: keep it for every new video

# --- Pacing (checked by the Blender kit) --------------------------------------
# 1.5 s cuts felt too hectic: calmer, but never static
SHOT_MIN = 1.8          # warn if a shot is shorter (s)
SHOT_MAX = 4.5          # warn if a shot is longer (s)
EVENT_GAP_MAX = 2.5     # warn if nothing new happens for longer (s)

# --- Fonts (built by `sk setup` into assets/fonts) ------------------------
FONT_DISPLAY = "SK Display"   # Bricolage Grotesque ExtraBold (3D text + captions)
FONT_TEXT = "SK Text"
FONT_MONO = "SK Mono"
FONT_FILES = {FONT_DISPLAY: "SKDisplay.ttf", FONT_TEXT: "SKText.ttf", FONT_MONO: "SKMono.ttf"}

# --- Captions (pixels at 1080x1920) ---------------------------------------
CAP_BAND_Y = 1180       # top of caption band (YouTube UI covers below ~1550)
CAP_BAND_H = 380
CAP_FONT_SIZE = 88
CAP_MAX_CHARS = 16
CAP_MAX_WORDS = 3
CAP_TEXT = "#FFFFFF"
CAP_STROKE_COLOR = "#14121A"
CAP_STROKE = 12
CAP_ACTIVE_BG = "#FFD23F"     # marker behind the spoken word
CAP_ACTIVE_TEXT = "#14121A"
CAP_EMPH = "#FF4D4D"          # *emphasized* words
CAP_UPCOMING_ALPHA = 0.0      # 0 = words appear as spoken (snappier)

# --- Post (assembly) -----------------------------------------------------
GRAIN = 0
VIGNETTE = False
MUSIC_DB = -22
SFX_DB = -20             # SFX sit well below the voice; louder distracts
LUFS = -14
