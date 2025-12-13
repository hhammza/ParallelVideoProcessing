BG_PRIMARY = "#0A0E14"
BG_SECONDARY = "#151A23"
BG_ELEVATED = "#1E2431"
BG_HOVER = "#252D3D"
BG_GLASS = "rgba(30, 36, 49, 0.85)"

ACCENT_PRIMARY = "#5B8FF9"
ACCENT_PRIMARY_HOVER = "#4A7EE8"
ACCENT_PRIMARY_GLOW = "rgba(91, 143, 249, 0.4)"
ACCENT_SUCCESS = "#52C41A"
ACCENT_SUCCESS_GLOW = "rgba(82, 196, 26, 0.3)"
ACCENT_WARNING = "#FAAD14"
ACCENT_WARNING_GLOW = "rgba(250, 173, 20, 0.3)"
ACCENT_ERROR = "#F5222D"
ACCENT_ERROR_GLOW = "rgba(245, 34, 45, 0.3)"
ACCENT_INFO = "#7C5CFC"
ACCENT_INFO_GLOW = "rgba(124, 92, 252, 0.3)"
ACCENT_CYAN = "#13C2C2"
ACCENT_MAGENTA = "#EB2F96"
ACCENT_PURPLE = "#9254DE"

GRADIENT_PRIMARY = "linear-gradient(135deg, #5B8FF9 0%, #7C5CFC 100%)"
GRADIENT_SUCCESS = "linear-gradient(135deg, #52C41A 0%, #13C2C2 100%)"
GRADIENT_WARNING = "linear-gradient(135deg, #FAAD14 0%, #F5222D 100%)"

TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#A8B4C8"
TEXT_TERTIARY = "#6E7B91"
TEXT_DISABLED = "#475169"
TEXT_ACCENT = "#5B8FF9"

BORDER_SUBTLE = "#2A3344"
BORDER_DEFAULT = "#3D4A5E"
BORDER_FOCUS = "#5B8FF9"
BORDER_PRIMARY = "#5B8FF9"
BORDER_SUCCESS = "#52C41A"
BORDER_WARNING = "#FAAD14"
BORDER_ERROR = "#F5222D"
BORDER_INFO = "#7C5CFC"
BORDER_GRADIENT = "linear-gradient(90deg, #5B8FF9, #7C5CFC, #52C41A)"

STATUS_PROCESSING = "#9254DE"
STATUS_PROCESSING_GLOW = "rgba(146, 84, 222, 0.3)"
STATUS_IDLE = "#6E7B91"
STATUS_COMPLETE = "#52C41A"
STATUS_COMPLETE_GLOW = "rgba(82, 196, 26, 0.3)"

# ============================================================================
# TYPOGRAPHY - Clear hierarchy
# ============================================================================

# Font Families
FONT_FAMILY_PRIMARY = "Inter"
FONT_FAMILY_SECONDARY = "SF Pro Display"
FONT_FAMILY_MONO = "JetBrains Mono"
FONT_FAMILY_FALLBACK = "Segoe UI"

# Font Sizes & Weights
FONT_HERO = (FONT_FAMILY_PRIMARY, 28, "bold")
FONT_H1 = (FONT_FAMILY_PRIMARY, 22, "bold")
FONT_H2 = (FONT_FAMILY_PRIMARY, 18, "bold")
FONT_H3 = (FONT_FAMILY_PRIMARY, 16, "bold")
FONT_H4 = (FONT_FAMILY_PRIMARY, 14, "bold")
FONT_BODY_LARGE = (FONT_FAMILY_FALLBACK, 14)
FONT_BODY = (FONT_FAMILY_FALLBACK, 13)
FONT_BODY_SMALL = (FONT_FAMILY_FALLBACK, 12)
FONT_CAPTION = (FONT_FAMILY_FALLBACK, 11)
FONT_MONO = (FONT_FAMILY_MONO, 11)

# ============================================================================
# SPACING - 8px base unit
# ============================================================================

SPACE_XS = 4
SPACE_SM = 8
SPACE_MD = 16
SPACE_LG = 24
SPACE_XL = 32
SPACE_2XL = 48

# ============================================================================
# DIMENSIONS - Refined spacing
# ============================================================================

# Corner Radius - Smooth and modern
RADIUS_SM = 8
RADIUS_MD = 10
RADIUS_LG = 14
RADIUS_XL = 18
RADIUS_FULL = 999

# Component Heights
HEIGHT_BUTTON_SM = 34
HEIGHT_BUTTON_MD = 42
HEIGHT_BUTTON_LG = 52
HEIGHT_INPUT = 42
HEIGHT_CARD_SM = 100
HEIGHT_CARD_MD = 140

# Border Widths
BORDER_WIDTH_THIN = 1
BORDER_WIDTH_MEDIUM = 2
BORDER_WIDTH_THICK = 3
BORDER_WIDTH_ACCENT = 2

# ============================================================================
# SHADOWS & GLOWS - Dramatic depth and highlights
# ============================================================================

# Box Shadows - Layered depth
SHADOW_SM = "0 2px 4px rgba(0, 0, 0, 0.08)"
SHADOW_MD = "0 4px 12px rgba(0, 0, 0, 0.15)"
SHADOW_LG = "0 8px 24px rgba(0, 0, 0, 0.25)"
SHADOW_XL = "0 12px 40px rgba(0, 0, 0, 0.35)"

# Colored Shadows - Vibrant highlights
SHADOW_PRIMARY = "0 4px 16px rgba(91, 143, 249, 0.25)"
SHADOW_SUCCESS = "0 4px 16px rgba(82, 196, 26, 0.25)"
SHADOW_WARNING = "0 4px 16px rgba(250, 173, 20, 0.25)"
SHADOW_ERROR = "0 4px 16px rgba(245, 34, 45, 0.25)"
SHADOW_INFO = "0 4px 16px rgba(124, 92, 252, 0.25)"

# Glow Effects - Ambient lighting
GLOW_PRIMARY = "0 0 20px rgba(91, 143, 249, 0.4)"
GLOW_SUCCESS = "0 0 20px rgba(82, 196, 26, 0.4)"
GLOW_WARNING = "0 0 20px rgba(250, 173, 20, 0.4)"
GLOW_ERROR = "0 0 20px rgba(245, 34, 45, 0.4)"
GLOW_SOFT = "0 0 30px rgba(91, 143, 249, 0.15)"

# Inner Shadows - Depth and inset
SHADOW_INSET = "inset 0 2px 4px rgba(0, 0, 0, 0.1)"
SHADOW_INSET_DEEP = "inset 0 4px 8px rgba(0, 0, 0, 0.2)"
SHADOW_XL = "0 20px 25px rgba(0, 0, 0, 0.15)"

# ============================================================================
# ANIMATIONS
# ============================================================================

TRANSITION_FAST = 150    # ms
TRANSITION_NORMAL = 250  # ms
TRANSITION_SLOW = 350    # ms