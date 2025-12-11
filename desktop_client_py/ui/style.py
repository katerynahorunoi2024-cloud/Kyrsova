"""
Modern UI Theme for Social Media Platform
Glassmorphism Design with Dark Mode
"""

# Color Palette
COLORS = {
    # Primary Colors
    "primary": "#6366F1",           # Indigo
    "primary_dark": "#4F46E5",      # Dark Indigo
    "primary_light": "#818CF8",     # Light Indigo
    
    # Accent Colors
    "accent_pink": "#EC4899",       # Pink
    "accent_purple": "#A855F7",     # Purple
    "accent_blue": "#0EA5E9",       # Blue
    
    # Neutral Colors
    "dark_bg": "#0F172A",           # Very Dark Blue
    "card_bg": "#1E293B",           # Dark Blue
    "card_hover": "#334155",        # Medium Dark Blue
    "input_bg": "#1E293B",          # Dark Input
    "border": "#334155",            # Border Color
    
    # Text Colors
    "text_primary": "#F1F5F9",      # Light Text
    "text_secondary": "#CBD5E1",    # Medium Text
    "text_muted": "#94A3B8",        # Muted Text
    
    # Status Colors
    "success": "#10B981",
    "error": "#EF4444",
    "warning": "#F59E0B",
    "info": "#0EA5E9",
}

# Global Stylesheet
GLOBAL_STYLE = f"""
* {{
    margin: 0;
    padding: 0;
    border: none;
}}

QWidget {{
    background-color: {COLORS['dark_bg']};
    color: {COLORS['text_primary']};
    font-family: 'Segoe UI', 'Ubuntu', sans-serif;
    font-size: 13px;
}}

QLabel {{
    color: {COLORS['text_primary']};
    background-color: transparent;
}}

QLineEdit, QTextEdit {{
    background-color: {COLORS['input_bg']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
    padding: 12px 16px;
    font-size: 13px;
    selection-background-color: {COLORS['primary']};
}}

QLineEdit:focus, QTextEdit:focus {{
    border: 2px solid {COLORS['primary']};
    background-color: rgba(99, 102, 241, 0.05);
}}

QLineEdit::placeholder {{
    color: {COLORS['text_muted']};
}}

QPushButton {{
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 600;
    font-size: 13px;
    border: none;
}}

QComboBox {{
    background-color: {COLORS['input_bg']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px;
}}

QScrollBar:vertical {{
    background-color: {COLORS['dark_bg']};
    width: 8px;
}}

QScrollBar::handle:vertical {{
    background-color: {COLORS['border']};
    border-radius: 4px;
    min-height: 20px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {COLORS['card_hover']};
}}

QMessageBox {{
    background-color: {COLORS['dark_bg']};
}}

QMessageBox QLabel {{
    color: {COLORS['text_primary']};
}}

QDialog {{
    background-color: {COLORS['dark_bg']};
}}
"""

# Стилі кнопок
PRIMARY_BUTTON = f"""
QPushButton {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {COLORS['primary']}, stop:1 {COLORS['primary_light']});
    color: white;
    border-radius: 8px;
    padding: 12px 24px;
    font-weight: 600;
    border: none;
}}

QPushButton:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {COLORS['primary_dark']}, stop:1 {COLORS['primary']});
    padding: 12px 28px;
}}

QPushButton:pressed {{
    padding: 12px 22px;
}}
"""

SECONDARY_BUTTON = f"""
QPushButton {{
    background-color: {COLORS['card_bg']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: {COLORS['card_hover']};
    border: 1px solid {COLORS['primary']};
}}

QPushButton:pressed {{
    background-color: {COLORS['border']};
}}
"""

DANGER_BUTTON = f"""
QPushButton {{
    background-color: {COLORS['error']};
    color: white;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 600;
    border: none;
}}

QPushButton:hover {{
    background-color: #DC2626;
}}

QPushButton:pressed {{
    background-color: #B91C1C;
}}
"""

SUCCESS_BUTTON = f"""
QPushButton {{
    background-color: {COLORS['success']};
    color: white;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 600;
    border: none;
}}

QPushButton:hover {{
    background-color: #059669;
}}

QPushButton:pressed {{
    background-color: #047857;
}}
"""

# Стилі введення
LARGE_INPUT = f"""
QLineEdit {{
    background-color: {COLORS['input_bg']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
    padding: 16px 14px;
    font-size: 14px;
    min-height: 30px;
    selection-background-color: {COLORS['primary']};
}}

QLineEdit:focus {{
    border: 2px solid {COLORS['primary']};
    background-color: rgba(99, 102, 241, 0.08);
}}
"""

# Стиль карточки
CARD_STYLE = f"""
QFrame {{
    background-color: {COLORS['card_bg']};
    border-radius: 12px;
    border: 1px solid {COLORS['border']};
}}
"""

# Стиль скляної карточки (для сучасного ефекту glassmorphism)
GLASS_CARD = f"""
QFrame {{
    background-color: rgba(30, 41, 59, 0.7);
    border-radius: 12px;
    border: 1px solid rgba(51, 65, 85, 0.5);
}}
"""
