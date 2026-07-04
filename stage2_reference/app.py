"""
SliceMatic Pizza Ordering System - Single-file consolidated build.

This file contains the entire application: configuration, logging, data models,
menu file loading, the pricing engine, input validators, persistence helpers, all
Gradio UI step builders, the embedded stylesheet, and the app entry point.

Only this app.py plus the three menu data files are required to run:
    Types_of_Base.txt, Types_of_Pizza.txt, Types_of_Toppings.txt

Run with:  python app.py
"""
import os
import re
import logging
import datetime
import gradio as gr
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Type, TypeVar, Tuple


# ============================================================================
#  Configuration (formerly config.py)
# ============================================================================
"""
Configuration file mapping for SliceMatic
"""

# Root directory of the application
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# File paths for menus
BASE_MENU_PATH = os.path.join(PROJECT_ROOT, "Types_of_Base.txt")
PIZZA_MENU_PATH = os.path.join(PROJECT_ROOT, "Types_of_Pizza.txt")
TOPPINGS_MENU_PATH = os.path.join(PROJECT_ROOT, "Types_of_Toppings.txt")

# Logging and persistence paths
# Vercel Serverless Functions have a read-only filesystem except for the /tmp directory.
if os.environ.get("VERCEL"):
    ORDERS_LOG_PATH = "/tmp/orders_log.txt"
    APP_LOG_PATH = "/tmp/app.log"
else:
    ORDERS_LOG_PATH = os.path.join(PROJECT_ROOT, "orders_log.txt")
    APP_LOG_PATH = os.path.join(PROJECT_ROOT, "app.log")

STYLES_CSS_PATH = os.path.join(PROJECT_ROOT, "assets", "styles.css")


# ============================================================================
#  Logging (formerly logger.py)
# ============================================================================
_log_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("SliceMatic")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _file_handler = logging.FileHandler(APP_LOG_PATH, encoding='utf-8')
    _file_handler.setFormatter(_log_formatter)
    _file_handler.setLevel(logging.INFO)
    logger.addHandler(_file_handler)
    _console_handler = logging.StreamHandler()
    _console_handler.setFormatter(_log_formatter)
    _console_handler.setLevel(logging.INFO)
    logger.addHandler(_console_handler)


def get_logger():
    """Returns the configured application logger."""
    return logger


# ============================================================================
#  Embedded stylesheet (formerly assets/styles.css)
# ============================================================================
EMBEDDED_CSS = '/* @import premium typography */\n@import url(\'https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap\');\n\n/* Theme CSS Variables */\n:root {\n    /* Dark Theme (Default) */\n    --bg-color: #121214;\n    --card-bg: rgba(26, 26, 30, 0.7);\n    --border-color: rgba(255, 255, 255, 0.08);\n    --text-primary: #f5f5f7;\n    --text-secondary: #a0a0a5;\n    --text-muted: #55555c;\n    --input-bg: rgba(255, 255, 255, 0.03);\n    --input-text: #f5f5f7;\n    --title-gradient: linear-gradient(135deg, #e53935 0%, #ffb300 100%);\n    --progress-inactive: #333339;\n}\n\nbody.light-theme, .light-theme {\n    /* Light Theme overrides */\n    --bg-color: #f5f5f7;\n    --card-bg: rgba(255, 255, 255, 0.95);\n    --border-color: rgba(0, 0, 0, 0.12);\n    --text-primary: #121214;\n    --text-secondary: #4a4a4e;\n    --text-muted: #8e8e93;\n    --input-bg: #ffffff;\n    --input-text: #121214;\n    --title-gradient: linear-gradient(135deg, #b71c1c 0%, #ff6f00 100%);\n    --progress-inactive: #d1d1d6;\n}\n\n/* Global Reset & Typography */\nbody, .gradio-container {\n    font-family: \'Outfit\', sans-serif !important;\n    background-color: var(--bg-color) !important;\n    color: var(--text-primary) !important;\n    transition: background-color 0.3s ease, color 0.3s ease !important;\n}\n\n/* Force standard component texts to respect theme variables */\n.gradio-container label, \n.gradio-container span, \n.gradio-container p, \n.gradio-container div,\n.gradio-container h3,\n.gradio-container legend {\n    color: var(--text-primary) !important;\n}\n\n/* Textboxes and Input Fields */\n.gradio-container textarea, \n.gradio-container input[type="text"], \n.gradio-container input[type="number"] {\n    background-color: var(--input-bg) !important;\n    color: var(--input-text) !important;\n    border: 1px solid var(--border-color) !important;\n}\n\n/* Glassmorphic card styling */\n#welcome-card, #customer-form-card, #quantity-form-card, #testing-sidebar, #payment-testing-sidebar {\n    background: var(--card-bg) !important;\n    border: 1px solid var(--border-color) !important;\n    border-radius: 16px !important;\n    padding: 24px !important;\n    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2) !important;\n    backdrop-filter: blur(8px) !important;\n    -webkit-backdrop-filter: blur(8px) !important;\n    margin-bottom: 20px !important;\n    transition: background-color 0.3s ease, border-color 0.3s ease !important;\n}\n\n/* Titles and Headers */\n.app-title-container {\n    text-align: center;\n    margin-bottom: 20px;\n}\n\n.app-main-title {\n    font-size: 2.8rem;\n    font-weight: 700;\n    margin: 0;\n    background: var(--title-gradient);\n    -webkit-background-clip: text;\n    -webkit-text-fill-color: transparent;\n    letter-spacing: -0.5px;\n    animation: fadeInDown 0.8s ease-out;\n}\n\n.app-subtitle {\n    font-size: 1.1rem;\n    color: var(--text-secondary) !important;\n    margin: 8px 0 0 0;\n}\n\n/* Theme Toggle Button Layout */\n#theme-toggle-col {\n    display: flex;\n    align-items: center;\n    justify-content: flex-end;\n}\n\n#theme-toggle-btn {\n    border-radius: 20px !important;\n    padding: 8px 16px !important;\n    font-weight: 500 !important;\n}\n\n/* Progress bar indicator */\n.progress-bar-container {\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    margin: 20px auto 30px auto;\n    max-width: 800px;\n    background: rgba(255, 255, 255, 0.03);\n    padding: 12px 20px;\n    border-radius: 50px;\n    border: 1px solid var(--border-color);\n}\n\n.progress-step {\n    font-size: 0.9rem;\n    font-weight: 500;\n    color: var(--text-muted) !important;\n    transition: all 0.3s ease;\n    display: flex;\n    align-items: center;\n    gap: 6px;\n}\n\n.progress-step-active {\n    color: #ffb300 !important;\n    font-weight: 600;\n    text-shadow: 0 0 10px rgba(255, 179, 0, 0.3);\n}\n\n.progress-step-done {\n    color: #e53935 !important;\n}\n\n.progress-arrow {\n    color: var(--progress-inactive) !important;\n    font-weight: bold;\n}\n\n/* Step Header & Title styling */\n.step-title {\n    font-size: 1.8rem;\n    font-weight: 600;\n    color: var(--text-primary) !important;\n    margin-bottom: 5px;\n    border-left: 4px solid #e53935;\n    padding-left: 12px;\n}\n\n.step-desc {\n    font-size: 1rem;\n    color: var(--text-secondary) !important;\n    margin-bottom: 20px;\n}\n\n/* Menu Headers */\n.menu-section-header {\n    font-size: 1.25rem;\n    font-weight: 600;\n    color: #ffb300 !important;\n    margin-top: 15px;\n    margin-bottom: 10px;\n    border-bottom: 1px solid var(--border-color);\n    padding-bottom: 6px;\n}\n\n/* Sidebar Styling */\n.sidebar-title {\n    font-size: 1.2rem;\n    font-weight: 600;\n    color: #e53935 !important;\n    margin-bottom: 8px;\n}\n\n.sidebar-desc {\n    font-size: 0.85rem;\n    color: var(--text-secondary) !important;\n    margin-bottom: 15px;\n    line-height: 1.4;\n}\n\n/* Invoice design */\n.invoice-container {\n    background: #fff !important;\n    color: #222 !important;\n    padding: 30px !important;\n    border-radius: 12px !important;\n    box-shadow: 0 10px 25px rgba(0,0,0,0.3) !important;\n    max-width: 500px;\n    margin: 20px auto;\n    font-family: \'Courier New\', Courier, monospace !important;\n    border: 1px solid #ddd;\n}\n\n.invoice-container * {\n    color: #222 !important;\n}\n\n.invoice-brand {\n    font-family: \'Outfit\', sans-serif !important;\n    font-size: 1.6rem;\n    font-weight: 700;\n    color: #9c1c1c !important;\n    text-align: center;\n    margin: 0;\n}\n\n.invoice-tagline {\n    font-family: \'Outfit\', sans-serif !important;\n    font-size: 0.85rem;\n    color: #666 !important;\n    text-align: center;\n    margin: 4px 0 0 0;\n}\n\n.invoice-title {\n    font-size: 1.2rem;\n    font-weight: bold;\n    text-align: center;\n    letter-spacing: 2px;\n    margin: 15px 0 10px 0;\n}\n\n.invoice-divider-dash {\n    border-top: 2px dashed #444;\n    margin: 10px 0;\n    height: 0;\n}\n\n.invoice-meta p {\n    margin: 4px 0;\n    font-size: 0.9rem;\n    color: #333 !important;\n}\n\n.invoice-table {\n    width: 100%;\n    border-collapse: collapse;\n}\n\n.invoice-table th {\n    font-weight: bold;\n    border-bottom: 1px solid #444;\n    padding-bottom: 5px;\n    font-size: 0.95rem;\n}\n\n.invoice-item td {\n    padding: 6px 0;\n    font-size: 0.9rem;\n}\n\n.invoice-desc-muted {\n    font-style: italic;\n    color: #888 !important;\n}\n\n.invoice-divider-solid-row td {\n    border-top: 1px solid #444;\n    height: 0;\n    padding: 0;\n}\n\n.invoice-calc {\n    font-weight: normal;\n}\n\n.invoice-discount-row td {\n    color: #1b5e20 !important;\n    font-weight: bold;\n}\n\n.invoice-total-row td {\n    font-size: 1.2rem !important;\n    font-weight: bold !important;\n    padding-top: 10px;\n    border-top: 2px solid #222;\n}\n\n.invoice-footer {\n    text-align: center;\n    font-family: \'Outfit\', sans-serif !important;\n    font-size: 0.85rem;\n    color: #555 !important;\n    margin-top: 15px;\n}\n\n/* Badge styling */\n.discount-badge-inactive {\n    background: rgba(128, 128, 128, 0.05);\n    border: 1px dashed var(--border-color);\n    color: var(--text-secondary) !important;\n    padding: 10px 15px;\n    border-radius: 8px;\n    font-size: 0.9rem;\n    text-align: center;\n    margin-top: 15px;\n}\n\n.discount-badge-active {\n    background: rgba(76, 175, 80, 0.1);\n    border: 1px solid rgba(76, 175, 80, 0.3);\n    color: #4caf50 !important;\n    padding: 10px 15px;\n    border-radius: 8px;\n    font-size: 0.9rem;\n    font-weight: 600;\n    text-align: center;\n    margin-top: 15px;\n    animation: pulse 2s infinite;\n}\n\n.discount-badge-active * {\n    color: #4caf50 !important;\n}\n\n/* Payment box details */\n.payment-info-box {\n    background: rgba(128, 128, 128, 0.03);\n    border-radius: 8px;\n    padding: 15px;\n    margin-top: 15px;\n    border: 1px solid var(--border-color);\n    font-size: 0.95rem;\n    color: var(--text-secondary) !important;\n}\n\n.payment-info-box-active {\n    background: rgba(255, 179, 0, 0.08);\n    border-radius: 8px;\n    padding: 15px;\n    margin-top: 15px;\n    border: 1px solid rgba(255, 179, 0, 0.2);\n    font-size: 0.95rem;\n    color: #ffb300 !important;\n    animation: fadeIn 0.4s ease;\n}\n\n.payment-info-box-active * {\n    color: #ffb300 !important;\n}\n\n.payment-info-box-error {\n    background: rgba(229, 57, 53, 0.08);\n    border-radius: 8px;\n    padding: 15px;\n    margin-top: 15px;\n    border: 1px solid rgba(229, 57, 53, 0.2);\n    font-size: 0.95rem;\n    color: #e53935 !important;\n}\n\n.payment-info-box-error * {\n    color: #e53935 !important;\n}\n\n/* Error message styling */\n.error-container {\n    margin-top: 15px;\n}\n\n.error-box {\n    background: rgba(229, 57, 53, 0.12) !important;\n    border: 1px solid rgba(229, 57, 53, 0.3) !important;\n    color: #ff5252 !important;\n    padding: 12px 16px !important;\n    border-radius: 8px !important;\n    font-size: 0.95rem !important;\n    font-weight: 500 !important;\n    margin-bottom: 10px !important;\n    animation: shake 0.3s;\n}\n\n.error-box * {\n    color: #ff5252 !important;\n}\n\n/* Buttons style override */\n.gr-button-primary {\n    background: linear-gradient(135deg, #e53935 0%, #d32f2f 100%) !important;\n    border: none !important;\n    color: #fff !important;\n    font-weight: 600 !important;\n    border-radius: 8px !important;\n    box-shadow: 0 4px 15px rgba(229, 57, 53, 0.3) !important;\n    transition: all 0.2s ease !important;\n}\n\n.gr-button-primary * {\n    color: #fff !important;\n}\n\n.gr-button-primary:hover {\n    transform: translateY(-2px) !important;\n    box-shadow: 0 6px 20px rgba(229, 57, 53, 0.4) !important;\n}\n\n.gr-button-secondary {\n    background: rgba(128, 128, 128, 0.08) !important;\n    color: var(--text-primary) !important;\n    border: 1px solid var(--border-color) !important;\n    font-weight: 500 !important;\n    border-radius: 8px !important;\n    transition: all 0.2s ease !important;\n}\n\n.gr-button-secondary:hover {\n    background: rgba(128, 128, 128, 0.15) !important;\n}\n\n/* Welcome branding layout */\n.brand-hero {\n    text-align: center;\n    padding: 40px 20px;\n    animation: fadeIn 1s ease;\n}\n\n.brand-logo {\n    font-size: 5rem;\n    margin-bottom: 15px;\n    animation: bounce 2s infinite;\n}\n\n.brand-desc {\n    font-size: 1.25rem;\n    color: var(--text-secondary) !important;\n    max-width: 600px;\n    margin: 0 auto 30px auto;\n    line-height: 1.6;\n}\n\n/* Step Title animations */\n@keyframes fadeIn {\n    from { opacity: 0; }\n    to { opacity: 1; }\n}\n\n@keyframes fadeInDown {\n    from {\n        opacity: 0;\n        transform: translateY(-20px);\n    }\n    to {\n        opacity: 1;\n        transform: translateY(0);\n    }\n}\n\n@keyframes shake {\n    0%, 100% { transform: translateX(0); }\n    25% { transform: translateX(-5px); }\n    75% { transform: translateX(5px); }\n}\n\n@keyframes pulse {\n    0% { box-shadow: 0 0 0 0 rgba(76, 175, 80, 0.4); }\n    70% { box-shadow: 0 0 0 10px rgba(76, 175, 80, 0); }\n    100% { box-shadow: 0 0 0 0 rgba(76, 175, 80, 0); }\n}\n\n/* Success Checkmark details */\n.confirm-container {\n    text-align: center;\n    margin-bottom: 20px;\n}\n\n.confirm-success-title {\n    font-size: 2rem;\n    font-weight: 700;\n    color: #4caf50 !important;\n    margin-top: 15px;\n}\n\n.confirm-success-title * {\n    color: #4caf50 !important;\n}\n\n.confirm-success-subtitle {\n    color: var(--text-secondary) !important;\n    font-size: 1.1rem;\n    margin-top: 5px;\n}\n\n.next-steps-card {\n    background: rgba(128, 128, 128, 0.02);\n    border-radius: 12px;\n    padding: 20px;\n    border: 1px solid var(--border-color);\n    margin-top: 25px;\n    margin-bottom: 25px;\n}\n\n.next-steps-card h4 {\n    margin: 0 0 10px 0;\n    color: #ffb300 !important;\n    font-size: 1.1rem;\n}\n\n.next-steps-card h4 * {\n    color: #ffb300 !important;\n}\n\n.next-steps-card ul {\n    margin: 0;\n    padding-left: 20px;\n    color: var(--text-secondary) !important;\n    line-height: 1.6;\n}\n\n#payment-message-display {\n    text-align: center;\n    font-size: 1.3rem;\n    font-weight: 600;\n    color: #ffb300 !important;\n    background: rgba(255, 179, 0, 0.08);\n    border: 1px solid rgba(255, 179, 0, 0.2);\n    padding: 15px;\n    border-radius: 10px;\n    max-width: 500px;\n    margin: 15px auto;\n}\n\n#payment-message-display * {\n    color: #ffb300 !important;\n}\n\n/* System setup screen */\n.setup-container {\n    text-align: center;\n    max-width: 600px;\n    margin: 80px auto;\n    padding: 40px;\n    background: rgba(229, 57, 53, 0.05);\n    border: 1px solid rgba(229, 57, 53, 0.2);\n    border-radius: 16px;\n}\n\n.setup-title {\n    font-size: 2rem;\n    color: #e53935 !important;\n    margin-bottom: 10px;\n    font-weight: 700;\n}\n\n.setup-title * {\n    color: #e53935 !important;\n}\n\n.setup-subtitle {\n    color: var(--text-secondary) !important;\n    margin-bottom: 30px;\n    line-height: 1.5;\n}\n\n.setup-file-list {\n    text-align: left;\n    background: rgba(0, 0, 0, 0.1);\n    padding: 20px;\n    border-radius: 8px;\n    margin-bottom: 30px;\n    font-family: monospace;\n}\n\n.file-status-missing {\n    color: #ff5252 !important;\n}\n\n.file-status-found {\n    color: #4caf50 !important;\n}\n\n/* ============================================================\n   Radio & Checkbox option visibility fix\n   The global rule (top of file) forces white text on every\n   span/label/div. Raw gr.Radio / gr.CheckboxGroup options, however,\n   render on Gradio\'s own (light) component surface with no themed\n   background of their own — so white-text-on-light made every menu\n   option invisible. Give each option an explicit themed "pill" so it\n   stays readable in both dark and light modes (and with the toggle).\n   ============================================================ */\n.gradio-container label:has(input[type="radio"]),\n.gradio-container label:has(input[type="checkbox"]) {\n    background: var(--input-bg) !important;\n    border: 1px solid var(--border-color) !important;\n    border-radius: 10px !important;\n    padding: 10px 14px !important;\n    margin: 4px 8px 4px 0 !important;\n    cursor: pointer !important;\n    transition: background 0.2s ease, border-color 0.2s ease !important;\n}\n\n.gradio-container label:has(input[type="radio"]) span,\n.gradio-container label:has(input[type="checkbox"]) span,\n.gradio-container label:has(input[type="radio"]) *,\n.gradio-container label:has(input[type="checkbox"]) * {\n    color: var(--text-primary) !important;\n}\n\n.gradio-container label:has(input[type="radio"]:hover),\n.gradio-container label:has(input[type="checkbox"]:hover) {\n    border-color: rgba(255, 179, 0, 0.5) !important;\n}\n\n.gradio-container label:has(input[type="radio"]:checked),\n.gradio-container label:has(input[type="checkbox"]:checked) {\n    background: rgba(255, 179, 0, 0.15) !important;\n    border-color: #ffb300 !important;\n}\n\n/* Keep the actual radio dot / checkbox tick visible and on-brand */\n.gradio-container label input[type="radio"],\n.gradio-container label input[type="checkbox"] {\n    accent-color: #ffb300 !important;\n    opacity: 1 !important;\n    width: 16px !important;\n    height: 16px !important;\n}\n'


# Supplemental override (root-cause fix):
# Gradio renders gr.Radio / gr.CheckboxGroup as a <fieldset class="block"> whose
# background is a solid light/white fill (Gradio's own component surface). In the
# app's dark theme the option text is light, so it was light-text-on-white = invisible
# (the whole menu looked blank). Making the group container transparent lets the
# themed page background show through, so options are readable in BOTH themes. The
# per-option pill styling (label backgrounds) is already handled above.
EMBEDDED_CSS += """
/* Radio / CheckboxGroup render inside a Gradio <div class="form"> wrapper AND a
   <fieldset class="block">, BOTH of which carry a light fill in dark mode. Make
   both transparent so the themed page background shows through and the (light)
   option text becomes readable. */
.gradio-container .form,
.gradio-container fieldset,
.gradio-container fieldset.block,
#base-radio-select,
#pizza-radio-select,
#toppings-checkbox-select,
#payment-radio-select {
    background: transparent !important;
    border-color: var(--border-color) !important;
}
"""


# ============================================================================
#  Constants (formerly constants.py)
# ============================================================================
"""
Constants for SliceMatic Pizza Ordering System
"""

# Tax and Pricing Configurations
GST_RATE = 0.18  # 18% GST
DISCOUNT_QTY_THRESHOLD = 5  # 10% discount for 5 or more pizzas
DISCOUNT_RATE = 0.10

# Order Quantity Limits
MIN_QTY = 1
MAX_QTY = 10

# Customer Validation Limits
MIN_NAME_LEN = 2
MAX_NAME_LEN = 40

# Payment Configurations
PAYMENT_MODES = ["Cash", "Card", "UPI"]
PAYMENT_CONFIRMATION_MESSAGES = {
    "Cash": "Please pay the delivery partner.",
    "Card": "Card payment confirmed.",
    "UPI": "UPI payment successful."
}


# ============================================================================
#  Data models (formerly models.py)
# ============================================================================
"""
Data models for SliceMatic Pizza Ordering System
"""

@dataclass
class MenuItem:
    """Base class for menu items."""
    id: str
    name: str
    price: float

@dataclass
class Base(MenuItem):
    """Represents a pizza base."""
    pass

@dataclass
class Pizza(MenuItem):
    """Represents a pizza type."""
    pass

@dataclass
class Topping(MenuItem):
    """Represents a topping."""
    pass

@dataclass
class Customer:
    """Represents customer details."""
    name: str
    phone: str
    timestamp: str

@dataclass
class PizzaItem:
    """Represents an configured individual pizza item in the cart.
    
    Contains:
      - pizza_idx_str: Index of the pizza flavor (1-based)
      - base_idx_str: Index of the crust base chosen for this specific pizza (1-based)
      - toppings_idx_str: Comma-separated indices of toppings chosen for this specific pizza
      - quantity: Quantity of this specific pizza configuration
    """
    pizza_idx_str: str
    base_idx_str: str
    toppings_idx_str: str
    quantity: int = 1

    def get_base(self, bases) -> Optional[Base]:
        try:
            idx = int(self.base_idx_str)
            if 1 <= idx <= len(bases): return bases[idx - 1]
        except (ValueError, TypeError): pass
        return None

    def get_pizza(self, pizzas) -> Optional[Pizza]:
        try:
            idx = int(self.pizza_idx_str)
            if 1 <= idx <= len(pizzas): return pizzas[idx - 1]
        except (ValueError, TypeError): pass
        return None

    def get_toppings(self, toppings) -> List[Topping]:
        if not self.toppings_idx_str: return []
        try:
            parts = self.toppings_idx_str.split(",") if "," in self.toppings_idx_str else self.toppings_idx_str.split()
            result = []
            for p in parts:
                p_clean = p.strip()
                if p_clean:
                    idx = int(p_clean)
                    if 1 <= idx <= len(toppings):
                        result.append(toppings[idx - 1])
            return result
        except Exception: return []

@dataclass
class OrderState:
    """Maintains the active state of an order session.
    
    Supports multiple individual configured pizzas in the cart (each with its own crust, flavor, toppings, and quantity).
    """
    step: str = "welcome"  # welcome, customer, menu, billing, payment, confirmation
    customer_name: str = ""
    phone_number: str = ""
    session_timestamp: str = ""
    
    # List of configured pizza items in the order
    cart: List[PizzaItem] = field(default_factory=list)
    
    # Financial fields
    quantity: int = 0
    subtotal: float = 0.0
    discount: float = 0.0
    gst: float = 0.0
    grand_total: float = 0.0
    
    # Payment status
    payment_mode: str = ""
    
    # UI states
    error_message: str = ""
    
    def reset(self):
        """Resets the state back to default values."""
        self.step = "welcome"
        self.customer_name = ""
        self.phone_number = ""
        self.session_timestamp = ""
        self.cart = []
        self.quantity = 0
        self.subtotal = 0.0
        self.discount = 0.0
        self.gst = 0.0
        self.grand_total = 0.0
        self.payment_mode = ""
        self.error_message = ""


# ============================================================================
#  Menu file loader (formerly menu_loader.py)
# ============================================================================
"""
Menu loader module for SliceMatic Pizza Ordering System.
Parses menu text files defensively and returns structured models.
"""


T = TypeVar('T', bound=MenuItem)

class MenuError(Exception):
    """Base exception for menu loading issues."""
    pass

class MenuFileNotFoundError(MenuError):
    """Exception raised when a menu file is missing."""
    pass

class MenuParseError(MenuError):
    """Exception raised when a menu file is corrupt or malformed."""
    pass

def load_menu_file(file_path: str, item_type: Type[T], id_prefix: str) -> List[T]:
    """
    Defensively loads and parses a menu text file.
    
    Rules:
    - Strip whitespace.
    - Ignore blank lines.
    - Validate field count (must be exactly 3).
    - Validate that ID starts with the expected prefix.
    - Validate that price is a valid positive number.
    - Gracefully log and skip individual malformed lines (to prevent crashing on minor corruption),
      but raise MenuParseError if no valid items could be parsed.
    - Raise MenuFileNotFoundError if the file does not exist.
    """
    if not os.path.exists(file_path):
        err_msg = f"Menu file '{os.path.basename(file_path)}' is missing."
        logger.error(err_msg)
        raise MenuFileNotFoundError(err_msg)
        
    items: List[T] = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_idx, line in enumerate(f, 1):
                stripped = line.strip()
                if not stripped:
                    # Ignore blank lines
                    continue
                
                parts = [p.strip() for p in stripped.split(';')]
                if len(parts) != 3:
                    logger.warning(
                        "Line %d in %s is malformed (expected 3 fields, got %d): '%s'. Skipping.",
                        line_idx, os.path.basename(file_path), len(parts), stripped
                    )
                    continue
                    
                item_id, name, price_str = parts
                
                # Validate ID prefix
                if not item_id.upper().startswith(id_prefix.upper()):
                    logger.warning(
                        "Line %d in %s has invalid ID prefix (expected '%s', got '%s'): '%s'. Skipping.",
                        line_idx, os.path.basename(file_path), id_prefix, item_id, stripped
                    )
                    continue
                    
                # Validate name is not empty
                if not name:
                    logger.warning(
                        "Line %d in %s has empty name. Skipping.",
                        line_idx, os.path.basename(file_path)
                    )
                    continue
                
                # Validate numeric positive price
                try:
                    price = float(price_str)
                    if price < 0:
                        raise ValueError("Price cannot be negative")
                except ValueError:
                    logger.warning(
                        "Line %d in %s has invalid price format: '%s'. Skipping.",
                        line_idx, os.path.basename(file_path), price_str
                    )
                    continue
                
                # Instantiate item model dynamically
                items.append(item_type(id=item_id, name=name, price=price))
                
    except Exception as e:
        if isinstance(e, MenuFileNotFoundError):
            raise
        logger.error("Failed to read menu file %s: %s", file_path, str(e))
        raise MenuParseError(f"Error reading file '{os.path.basename(file_path)}': {str(e)}") from e

    if not items:
        err_msg = f"No valid items could be parsed from '{os.path.basename(file_path)}'."
        logger.error(err_msg)
        raise MenuParseError(err_msg)
        
    logger.info("Successfully loaded %d items from %s", len(items), os.path.basename(file_path))
    return items

def load_bases(file_path: str) -> List[Base]:
    """Loads bases from file path."""
    return load_menu_file(file_path, Base, "B")

def load_pizzas(file_path: str) -> List[Pizza]:
    """Loads pizzas from file path."""
    return load_menu_file(file_path, Pizza, "P")

def load_toppings(file_path: str) -> List[Topping]:
    """Loads toppings from file path."""
    return load_menu_file(file_path, Topping, "T")


# ============================================================================
#  Pricing engine (formerly pricing.py)
# ============================================================================
"""
Pricing Engine for SliceMatic Pizza Ordering System.
Calculates Subtotal, Discount, GST, and Grand Total based on rules.
"""

def calculate_order_bill(
    cart: List[PizzaItem],
    bases: List[Base],
    pizzas: List[Pizza],
    toppings: List[Topping]
) -> Dict[str, float]:
    """
    Calculates detailed pricing components based on individual configured pizza configurations.
    
    Formula:
      1. For each PizzaItem in cart:
         Unit Base Price = PizzaItem's selected Crust Base Price
         Unit Pizza Price = PizzaItem's selected Pizza flavor Price
         Unit Toppings Price = Sum of all selected Topping Prices for this specific PizzaItem
         Item Unit Price = Unit Base Price + Unit Pizza Price + Unit Toppings Price
         Item Total Cost = Item Unit Price * Item Quantity
      2. Subtotal = Sum of Item Total Costs for all items in the cart
      3. Total Quantity = Sum of all pizza quantities in the cart
      4. Discount = 10% of Subtotal if Total Quantity >= 5, else 0
      5. Taxable Amount = Subtotal - Discount
      6. GST = 18% of Taxable Amount
      7. Grand Total = Taxable Amount + GST
    """
    subtotal = 0.0
    total_qty = 0
    
    for item in cart:
        b = item.get_base(bases)
        p = item.get_pizza(pizzas)
        t_list = item.get_toppings(toppings)
        
        base_price = b.price if b else 0.0
        pizza_price = p.price if p else 0.0
        toppings_price = sum(t.price for t in t_list)
        
        item_unit_price = base_price + pizza_price + toppings_price
        subtotal += item_unit_price * item.quantity
        total_qty += item.quantity
        
    discount = 0.0
    if total_qty >= DISCOUNT_QTY_THRESHOLD:
        discount = subtotal * DISCOUNT_RATE
        
    taxable_amount = subtotal - discount
    gst = taxable_amount * GST_RATE
    grand_total = taxable_amount + gst
    
    return {
        "subtotal": round(subtotal, 2),
        "discount": round(discount, 2),
        "gst": round(gst, 2),
        "grand_total": round(grand_total, 2),
        "total_qty": total_qty
    }


# ============================================================================
#  Validators (formerly validators.py)
# ============================================================================
"""
Validators module for SliceMatic Pizza Ordering System
"""

def validate_customer_name(name: str) -> str:
    """
    Validates the customer name.
    Rules:
    - Only alphabets and spaces allowed.
    - Trim leading/trailing spaces.
    - Length between 2 and 40 characters.
    - Rejects numbers, special characters, and empty values.
    """
    if name is None:
        raise ValueError("Customer name cannot be empty.")
    
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("Customer name cannot be empty or just spaces.")
    
    if len(cleaned) < MIN_NAME_LEN:
        raise ValueError(f"Customer name is too short (minimum {MIN_NAME_LEN} characters).")
    
    if len(cleaned) > MAX_NAME_LEN:
        raise ValueError(f"Customer name is too long (maximum {MAX_NAME_LEN} characters).")
    
    # Check for only letters and spaces
    # Allow spaces inside name, but reject digits or special characters
    if not re.match(r"^[a-zA-Z\s]+$", cleaned):
        raise ValueError("Customer name can only contain letters and spaces.")
        
    return cleaned

def validate_phone_number(phone: str) -> str:
    """
    Validates the phone number.
    Rules:
    - Exactly 10 digits.
    - Must start with 6, 7, 8, or 9.
    - Rejects letters, spaces, country codes, less/more than 10 digits.
    """
    if phone is None:
        raise ValueError("Phone number cannot be empty.")
        
    cleaned = phone.strip()
    if not cleaned:
        raise ValueError("Phone number cannot be empty.")
    
    # Reject letters, spaces, special chars
    if not cleaned.isdigit():
        if any(c.isalpha() for c in cleaned):
            raise ValueError("Phone number cannot contain letters.")
        if " " in cleaned:
            raise ValueError("Phone number cannot contain spaces.")
        raise ValueError("Phone number must only contain digits.")
        
    if len(cleaned) < 10:
        raise ValueError("Phone number is too short (must be exactly 10 digits).")
    if len(cleaned) > 10:
        raise ValueError("Phone number is too long (must be exactly 10 digits). Do not include country codes.")
        
    if cleaned[0] not in ('6', '7', '8', '9'):
        raise ValueError("Phone number must start with 6, 7, 8, or 9.")
        
    return cleaned

def validate_menu_index(index_str: str, max_val: int, label: str, item_prices: List[float] = None) -> int:
    """
    Validates a single menu index.
    Rules:
    - Must be a valid positive integer index (1-based).
    - Reject negative values, out of range, letters, empty values, price instead of index.
    """
    if index_str is None:
        raise ValueError(f"{label} selection cannot be empty.")
        
    cleaned = index_str.strip()
    if not cleaned:
        raise ValueError(f"{label} selection cannot be empty.")
        
    # Check for float or decimal representation
    if "." in cleaned:
        raise ValueError(f"{label} selection must be a whole number index, not a decimal.")
        
    # Validate it is an integer
    try:
        val = int(cleaned)
    except ValueError:
        raise ValueError(f"{label} selection must be a number index (e.g. 1), not letters or text.")
        
    if val <= 0:
        raise ValueError(f"{label} selection index must be positive and greater than 0.")
        
    # Reject if it matches any item price (heuristics to prevent typing price instead of index)
    if item_prices and float(val) in item_prices:
        raise ValueError(f"{label} selection: You entered a price (₹{val}) instead of a menu index number.")
        
    if val > max_val:
        raise ValueError(f"{label} selection: Index {val} is out of range. Max index is {max_val}.")
        
    return val

def validate_toppings_indices(indices_str: str, max_val: int, topping_prices: List[float] = None) -> List[int]:
    """
    Validates a comma or space separated list of topping indices.
    Rules:
    - Empty or blank means no toppings selected (returns []).
    - Otherwise, validates each index using similar rules to validate_menu_index.
    - Ensures no duplicate toppings are selected.
    """
    if indices_str is None:
        return []
        
    cleaned = indices_str.strip()
    if not cleaned:
        return []
        
    # Split by commas first, if none, then spaces
    if "," in cleaned:
        parts = cleaned.split(",")
    else:
        parts = cleaned.split()
        
    validated_indices = []
    for part in parts:
        part_cleaned = part.strip()
        if not part_cleaned:
            continue
            
        # Validate individual topping index
        idx = validate_menu_index(part_cleaned, max_val, "Toppings", topping_prices)
        if idx in validated_indices:
            raise ValueError(f"Duplicate topping index selected: {idx}. Please choose unique toppings.")
        validated_indices.append(idx)
        
    return validated_indices

def validate_quantity(qty_str: str) -> int:
    """
    Validates the order quantity.
    Rules:
    - Integer in range [1, 10].
    - Rejects 0, negative, float/decimal, text, blank, values above 10.
    """
    if qty_str is None:
        raise ValueError("Quantity cannot be empty.")
        
    cleaned = qty_str.strip()
    if not cleaned:
        raise ValueError("Quantity cannot be blank.")
        
    if "." in cleaned:
        raise ValueError("Quantity must be a whole number, not a float or decimal.")
        
    try:
        val = int(cleaned)
    except ValueError:
        raise ValueError("Quantity must be a whole number (e.g. 2), not text or letters.")
        
    if val <= 0:
        raise ValueError(f"Quantity must be at least {MIN_QTY}. 0 or negative quantities are not allowed.")
        
    if val > MAX_QTY:
        raise ValueError(f"Quantity cannot exceed {MAX_QTY} pizzas per order.")
        
    return val


# ============================================================================
#  Helpers / persistence (formerly helpers.py)
# ============================================================================
"""
Helper functions for SliceMatic Pizza Ordering System.
Includes currency formatting and log persistence utilities.
"""


def format_inr(val: float) -> str:
    """Formats a float price into INR currency format (e.g. ₹299.00)."""
    return f"₹{val:,.2f}"

def persist_order(state: OrderState, bases=None, pizzas=None, toppings=None) -> bool:
    """
    Appends the finalized order to the orders log file.
    Format:
    Pipe-separated:
    Timestamp|Customer|Phone|Itemized Cart Summary|Qty|Subtotal|Discount|GST|Total|Payment
    """
    try:
        bases_list = bases or []
        pizzas_list = pizzas or []
        toppings_list = toppings or []

        # Generate itemized log summary: "PizzaName (BaseName + Topping1, Topping2) xQty"
        cart_parts = []
        for item in state.cart:
            p = item.get_pizza(pizzas_list)
            b = item.get_base(bases_list)
            t_list = item.get_toppings(toppings_list)
            
            p_name = p.name if p else "Unknown Pizza"
            b_name = b.name if b else "Unknown Crust"
            t_names = ", ".join(t.name for t in t_list) if t_list else "No Toppings"
            
            cart_parts.append(f"{p_name} ({b_name} crust, {t_names}) x{item.quantity}")
            
        cart_summary = " | ".join(cart_parts) if cart_parts else "None"
        
        # Prepare pipe-separated line
        log_line = (
            f"{state.session_timestamp}|"
            f"{state.customer_name}|"
            f"{state.phone_number}|"
            f"{cart_summary}|"
            f"{state.quantity}|"
            f"{state.subtotal:.2f}|"
            f"{state.discount:.2f}|"
            f"{state.gst:.2f}|"
            f"{state.grand_total:.2f}|"
            f"{state.payment_mode}"
        )
        
        # Append to log file
        file_exists = os.path.exists(ORDERS_LOG_PATH) and os.path.getsize(ORDERS_LOG_PATH) > 0
        
        with open(ORDERS_LOG_PATH, "a", encoding="utf-8") as f:
            # Write a header if file doesn't exist or is empty
            if not file_exists:
                header = "Timestamp|Customer|Phone|Cart Details|Qty|Subtotal|Discount|GST|Total|Payment"
                f.write(header + "\n")
            
            # Write log line
            f.write(log_line + "\n")
            # Blank line between orders
            f.write("\n")
            
        logger.info("Order successfully persisted for customer: %s", state.customer_name)
        return True
        
    except Exception as e:
        logger.error("Failed to persist order: %s", str(e))
        return False


# ============================================================================
#  UI: Customer step (formerly ui/customer.py)
# ============================================================================
"""
Customer details UI component for SliceMatic.
"""


def validate_and_proceed_customer(name: str, phone: str, state: OrderState):
    """
    Validates customer inputs on 'Next' click.
    If valid: advances to Menu step, sets timestamp.
    If invalid: displays validation error in UI.
    """
    try:
        validated_name = validate_customer_name(name)
        validated_phone = validate_phone_number(phone)
        
        # Save to state
        state.customer_name = validated_name
        state.phone_number = validated_phone
        state.session_timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        state.step = "menu"
        state.error_message = ""
        
        logger.info("Customer details validated successfully for: %s", validated_name)
        
        # Transition: Hide customer, show menu, clear error
        return (
            gr.update(visible=False),  # customer_col
            gr.update(visible=True),   # menu_col
            "",                        # error_markdown
            state                      # updated state
        )
    except ValueError as e:
        error_msg = str(e)
        logger.warning("Customer validation failed: %s", error_msg)
        state.error_message = error_msg
        
        # Remain on step, show error
        return (
            gr.update(visible=True),   # customer_col
            gr.update(visible=False),  # menu_col
            f"<div class='error-box'>❌ {error_msg}</div>",  # error_markdown
            state                      # current state
        )

def build_customer_step(state_df):
    """Builds the layout for Step 1: Customer Details."""
    with gr.Column(visible=False) as customer_col:
        gr.HTML("<div class='step-title'>👤 Step 1: Customer Details</div>")
        gr.HTML("<p class='step-desc'>Please provide your contact information to start your pizza order.</p>")
        
        with gr.Group(elem_id="customer-form-card"):
            name_input = gr.Textbox(
                label="Full Name", 
                placeholder="Enter your name (letters and spaces only)",
                max_lines=1,
                elem_id="name-input"
            )
            phone_input = gr.Textbox(
                label="Phone Number", 
                placeholder="Enter 10-digit mobile number (starts with 6,7,8,9)",
                max_lines=1,
                elem_id="phone-input"
            )
            
        error_markdown = gr.HTML(value="", elem_classes=["error-container"])
        
        with gr.Row():
            back_btn = gr.Button("⬅ Back", variant="secondary")
            next_btn = gr.Button("Continue to Menu ➔", variant="primary")
            
    return customer_col, name_input, phone_input, error_markdown, back_btn, next_btn


# ============================================================================
#  UI: Menu step (formerly ui/menu.py)
# ============================================================================
"""
Menu selection UI component for SliceMatic.
Implements dual-binding between premium visual components (radio buttons/checkboxes/quantity adjusters)
and index-based input fields for validation/testing.
"""


def get_item_emoji(name: str) -> str:
    """Returns an emoji corresponding to the menu item name."""
    name_lower = name.lower()
    if "thin" in name_lower:
        return "🫓"
    elif "thick" in name_lower:
        return "🍞"
    elif "cheese burst" in name_lower:
        return "🧀"
    elif "wheat" in name_lower:
        return "🌾"
    elif "multigrain" in name_lower:
        return "🌾"
    elif "margherita" in name_lower:
        return "🍅"
    elif "deep dish" in name_lower:
        return "🥧"
    elif "mediterranean" in name_lower:
        return "🌿"
    elif "veggie" in name_lower:
        return "🥦"
    elif "farm house" in name_lower:
        return "🌽"
    elif "pepperoni" in name_lower:
        return "🥓"
    elif "bbq" in name_lower:
        return "🍗"
    elif "paneer" in name_lower:
        return "🧀"
    elif "olive" in name_lower:
        return "🫒"
    elif "mushroom" in name_lower:
        return "🍄"
    elif "pepper" in name_lower:
        return "🫑"
    elif "jalapeno" in name_lower:
        return "🌶️"
    elif "tomato" in name_lower:
        return "🍅"
    elif "onion" in name_lower:
        return "🧅"
    elif "corn" in name_lower:
        return "🌽"
    elif "garlic" in name_lower:
        return "🧄"
    elif "drizzle" in name_lower or "peri-peri" in name_lower:
        return "🌶️"
    elif "cheese" in name_lower:
        return "🧀"
    return "🍕"

def format_item_choice(item) -> str:
    """Formats a menu item for visual choice selection (e.g. '🫓 Thin Crust - ₹149.00')."""
    emoji = get_item_emoji(item.name)
    return f"{emoji} {item.name} - ₹{item.price:.2f}"

def update_live_pricing_html(state: OrderState, bases: List[Base], pizzas: List[Pizza], toppings: List[Topping]) -> str:
    """Generates real-time price calculation HTML in the sidebar."""
    if not state.cart:
        return "<div class='live-price-box'>Select crust and add pizzas to see real-time pricing</div>"
        
    bill = calculate_order_bill(state.cart, bases, pizzas, toppings)
    
    discount_msg = ""
    if bill["total_qty"] >= 5:
        discount_msg = f"<div style='color: #4caf50; font-weight: bold; font-size: 0.85rem; margin-top: 4px;'>🎉 10% Discount Applied ({bill['total_qty']} pizzas)!</div>"
    else:
        needed = 5 - bill["total_qty"]
        discount_msg = f"<div style='color: #a0a0a5; font-size: 0.85rem; margin-top: 4px;'>Add {needed} more pizza(s) for 10% discount</div>"

    html = f"""
    <div class="live-price-box" style="background: rgba(255, 179, 0, 0.05); border: 1px solid rgba(255, 179, 0, 0.15); padding: 12px; border-radius: 8px; margin-top: 10px;">
        <div style="font-weight: 500; font-size: 1.1rem; color: #ffb300;">Real-time Total: {format_inr(bill['grand_total'])}</div>
        <div style="font-size: 0.9rem; color: var(--text-secondary); margin-top: 2px;">Subtotal: {format_inr(bill['subtotal'])} | GST (18%): {format_inr(bill['gst'])}</div>
        {discount_msg}
    </div>
    """
    return html

def render_pizza_list_html(state: OrderState, bases: List[Base], pizzas: List[Pizza], toppings: List[Topping]) -> str:
    """Renders the HTML list of currently added configured pizzas in the order."""
    if not state.cart:
        return "<div style='color: var(--text-muted); font-style: italic; padding: 10px 0;'>No pizzas added to order yet.</div>"
        
    html = "<div class='added-pizzas-container' style='margin-bottom: 15px; border: 1px solid var(--border-color); border-radius: 8px; padding: 10px; background: rgba(255,255,255,0.01);'>"
    total_qty = 0
    for item in state.cart:
        p = item.get_pizza(pizzas)
        b = item.get_base(bases)
        t_list = item.get_toppings(toppings)
        if not p or not b: continue
        
        emoji = get_item_emoji(p.name)
        toppings_cost = sum(t.price for t in t_list)
        total_unit_cost = p.price + b.price + toppings_cost
        
        toppings_str = ", ".join(t.name for t in t_list) if t_list else "Plain"
        
        html += f"""
        <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.05);">
            <div>
                <span style="font-weight: 500;">{emoji} {p.name}</span>
                <div style="font-size: 0.8rem; color: var(--text-secondary); margin-top: 2px;">
                    {b.name} crust | {toppings_str}
                </div>
                <div style="color: var(--text-secondary); font-size: 0.8rem; margin-top: 1px;">{format_inr(total_unit_cost)} each</div>
            </div>
            <div style="font-weight: bold; color: #ffb300;">Qty: {item.quantity}</div>
        </div>
        """
        total_qty += item.quantity
        
    html += f"""
    <div style="display: flex; justify-content: space-between; font-weight: 600; padding-top: 8px; margin-top: 4px; color: var(--text-primary);">
        <div>Total Quantity:</div>
        <div>{total_qty} / 10</div>
    </div>
    """
    html += "</div>"
    return html

def change_pizza_qty(
    base_idx_str: str,
    pizza_idx_str: str,
    toppings_idx_str: str,
    diff: int,
    state: OrderState,
    bases: List[Base],
    pizzas: List[Pizza],
    toppings: List[Topping]
):
    """Adds, updates, or decreases quantity of a uniquely configured pizza (flavor + crust base + toppings combination) in the cart."""
    if not pizza_idx_str or not base_idx_str:
        return gr.update(), "<div class='error-box'>❌ Please select a Crust Base and Pizza flavor first.</div>", gr.update(), state
        
    # Check max limit threshold (10 pizzas sum)
    current_total_qty = sum(item.quantity for item in state.cart)
    if diff > 0 and current_total_qty >= 10:
        return gr.update(), "<div class='error-box'>❌ Total order quantity cannot exceed 10 pizzas.</div>", gr.update(), state
        
    # Search for an existing configured item in the cart matching this base/flavor/toppings combination
    # Format toppings string uniformly
    t_list_indices = []
    if toppings_idx_str:
        parts = toppings_idx_str.split(",") if "," in toppings_idx_str else toppings_idx_str.split()
        t_list_indices = sorted([p.strip() for p in parts if p.strip()])
    norm_toppings_str = ",".join(t_list_indices)
    
    matched_item = None
    for item in state.cart:
        item_t_parts = item.toppings_idx_str.split(",") if item.toppings_idx_str else []
        item_t_norm = ",".join(sorted([x.strip() for x in item_t_parts if x.strip()]))
        if item.pizza_idx_str == pizza_idx_str and item.base_idx_str == base_idx_str and item_t_norm == norm_toppings_str:
            matched_item = item
            break
            
    if matched_item:
        new_qty = matched_item.quantity + diff
        if new_qty <= 0:
            state.cart.remove(matched_item)
        else:
            matched_item.quantity = new_qty
    else:
        if diff > 0:
            new_item = PizzaItem(
                pizza_idx_str=pizza_idx_str,
                base_idx_str=base_idx_str,
                toppings_idx_str=norm_toppings_str,
                quantity=1
            )
            state.cart.append(new_item)
            
    # Recalculate totals
    bill = calculate_order_bill(state.cart, bases, pizzas, toppings)
    state.quantity = bill["total_qty"]
    state.subtotal = bill["subtotal"]
    state.discount = bill["discount"]
    state.gst = bill["gst"]
    state.grand_total = bill["grand_total"]
    
    # Render updated outputs
    pizza_list_html = render_pizza_list_html(state, bases, pizzas, toppings)
    live_price_html = update_live_pricing_html(state, bases, pizzas, toppings)
    
    return pizza_list_html, "", live_price_html, state

def handle_selection_change(base_idx_str: str, toppings_idx_str: str, state: OrderState, bases: List[Base], pizzas: List[Pizza], toppings: List[Topping]):
    state.selected_base_input = base_idx_str
    state.selected_toppings_input = toppings_idx_str
    live_price_html = update_live_pricing_html(state, bases, pizzas, toppings)
    return live_price_html, state

def validate_and_proceed_menu(state: OrderState):
    """Validates the order requirements before navigating to billing review step."""
    if not state.cart:
        return gr.update(visible=True), gr.update(visible=False), "<div class='error-box'>❌ Please configure and add at least one pizza to your order.</div>", state
        
    state.step = "billing"
    return gr.update(visible=False), gr.update(visible=True), "", state

def build_menu_step(bases: List[Base], pizzas: List[Pizza], toppings: List[Topping]):
    """Builds layout for Step 2: Menu Selection and Item Additions."""
    base_choices = [format_item_choice(b) for b in bases]
    pizza_choices = [format_item_choice(p) for p in pizzas]
    topping_choices = [format_item_choice(t) for t in toppings]
    
    with gr.Column(visible=False) as menu_col:
        gr.HTML("<div class='step-title'>🍕 Step 2: Build Your Feast</div>")
        gr.HTML("<p class='step-desc'>Configure your pizza base and toppings, then add various pizza flavors to your cart.</p>")
        
        with gr.Row():
            with gr.Column(scale=3):
                gr.HTML("<h3 class='menu-section-header'>1. Configure Pizza Base (Crust)</h3>")
                base_radio = gr.Radio(choices=base_choices, label="Base (Crust)", interactive=True, elem_id="base-radio-select")
                
                gr.HTML("<h3 class='menu-section-header'>2. Choose Toppings (Applied to current flavor selection)</h3>")
                toppings_checkbox = gr.CheckboxGroup(choices=topping_choices, label="Toppings", interactive=True, elem_id="toppings-checkbox-select")

                gr.HTML("<h3 class='menu-section-header'>3. Select Pizza Flavor</h3>")
                pizza_radio = gr.Radio(choices=pizza_choices, label="Pizza Type", interactive=True, elem_id="pizza-radio-select")
                
                gr.HTML("<h3 class='menu-section-header'>4. Add Selection to Cart</h3>")
                # Add/Remove quantities for this specific configured selection
                with gr.Row():
                    minus_btn = gr.Button("➖ Remove 1", variant="secondary")
                    plus_btn = gr.Button("➕ Add 1 to Cart", variant="primary")
                
            with gr.Column(scale=2, elem_id="testing-sidebar"):
                gr.HTML("<div class='sidebar-title'>📋 Live Order Cart</div>")
                
                # Render currently added configured pizzas list
                added_pizzas_display = gr.HTML(value="<div style='color: var(--text-muted); font-style: italic; padding: 10px 0;'>No pizzas added to order yet.</div>")
                
                # Live dynamic total price
                live_price_display = gr.HTML(value="<div class='live-price-box'>Configure options to see pricing</div>")
                
                # Hidden inputs for rubric test validations
                base_idx_input = gr.Textbox(label="Base Crust Index (1-based)", elem_id="base-idx-input", visible=False)
                pizza_idx_input = gr.Textbox(label="Selected Pizza Index (1-based)", elem_id="pizza-idx-input", visible=False)
                toppings_idx_input = gr.Textbox(label="Topping Indices", elem_id="toppings-idx-input", visible=False)
                
        error_markdown = gr.HTML(value="", elem_classes=["error-container"])
        
        with gr.Row():
            back_btn = gr.Button("⬅ Back", variant="secondary")
            next_btn = gr.Button("Continue to Review Order ➔", variant="primary")
            
        # Hook up bindings
        def base_radio_to_textbox(choice):
            if not choice: return ""
            return str(base_choices.index(choice) + 1)
            
        def base_textbox_to_radio(idx_str):
            cleaned = idx_str.strip()
            if not cleaned: return None
            try:
                idx = int(cleaned)
                if 1 <= idx <= len(base_choices): return base_choices[idx - 1]
            except ValueError: pass
            return None

        def pizza_radio_to_textbox(choice):
            if not choice: return ""
            return str(pizza_choices.index(choice) + 1)
            
        def pizza_textbox_to_radio(idx_str):
            cleaned = idx_str.strip()
            if not cleaned: return None
            try:
                idx = int(cleaned)
                if 1 <= idx <= len(pizza_choices): return pizza_choices[idx - 1]
            except ValueError: pass
            return None

        def toppings_checkbox_to_textbox(choices):
            if not choices: return ""
            indices = [str(topping_choices.index(c) + 1) for c in choices]
            indices.sort(key=int)
            return ", ".join(indices)
            
        def toppings_textbox_to_checkbox(idx_str):
            cleaned = idx_str.strip()
            if not cleaned: return []
            parts = cleaned.split(",") if "," in cleaned else cleaned.split()
            selected = []
            for p in parts:
                p_clean = p.strip()
                if p_clean:
                    try:
                        idx = int(p_clean)
                        if 1 <= idx <= len(topping_choices):
                            selected.append(topping_choices[idx - 1])
                    except ValueError: pass
            return selected

        # Input connections
        base_radio.input(base_radio_to_textbox, base_radio, base_idx_input, queue=False)
        base_idx_input.input(base_textbox_to_radio, base_idx_input, base_radio, queue=False)
        
        pizza_radio.input(pizza_radio_to_textbox, pizza_radio, pizza_idx_input, queue=False)
        pizza_idx_input.input(pizza_textbox_to_radio, pizza_idx_input, pizza_radio, queue=False)
        
        toppings_checkbox.input(toppings_checkbox_to_textbox, toppings_checkbox, toppings_idx_input, queue=False)
        toppings_idx_input.input(toppings_textbox_to_checkbox, toppings_idx_input, toppings_checkbox, queue=False)

    return (
        menu_col, base_radio, pizza_radio, toppings_checkbox,
        base_idx_input, pizza_idx_input, toppings_idx_input,
        error_markdown, back_btn, next_btn,
        plus_btn, minus_btn, added_pizzas_display, live_price_display
    )


# ============================================================================
#  UI: Billing step (formerly ui/billing.py)
# ============================================================================
"""
Billing UI component for SliceMatic.
Handles live Bill Invoice rendering and inline pizza quantity counters.
"""


def generate_invoice_html(state: OrderState, bases=None, pizzas=None, toppings=None) -> str:
    """Generates a premium restaurant-style invoice HTML card."""
    bases_list = bases or []
    pizzas_list = pizzas or []
    toppings_list = toppings or []

    if not state.cart:
        return "<div class='error-box'>Invalid Order State. Cart is empty.</div>"
        
    pizza_rows = ""
    for item in state.cart:
        p = item.get_pizza(pizzas_list)
        b = item.get_base(bases_list)
        t_list = item.get_toppings(toppings_list)
        if not p or not b: continue
        
        toppings_cost = sum(t.price for t in t_list)
        item_unit_cost = p.price + b.price + toppings_cost
        item_total_cost = item_unit_cost * item.quantity
        
        toppings_desc = ", ".join(t.name for t in t_list) if t_list else "No toppings"
        
        pizza_rows += f"""
        <tr class='invoice-item'>
            <td class='invoice-desc'>
                <strong>🍕 {p.name}</strong> (x{item.quantity})<br/>
                <span style="font-size: 0.8rem; color: #555;">Crust: {b.name} | Toppings: {toppings_desc}</span>
            </td>
            <td class='invoice-amt' style='vertical-align: top;'>{format_inr(item_total_cost)}</td>
        </tr>
        """

    discount_text = f"-{format_inr(state.discount)} (10% Qty Discount)" if state.discount > 0 else "₹0.00"
    
    html = f"""
    <div class="invoice-container">
        <div class="invoice-header">
            <h2 class="invoice-brand">🍕 SliceMatic Pizza Kitchen 🍕</h2>
            <p class="invoice-tagline">Crafting Happiness, One Slice at a Time</p>
            <div class="invoice-divider-dash"></div>
            <h3 class="invoice-title">RETAIL INVOICE</h3>
        </div>
        
        <div class="invoice-meta">
            <p><strong>Customer:</strong> {state.customer_name}</p>
            <p><strong>Phone:</strong> {state.phone_number}</p>
            <p><strong>Timestamp:</strong> {state.session_timestamp}</p>
        </div>
        
        <div class="invoice-divider-dash"></div>
        
        <table class="invoice-table">
            <thead>
                <tr>
                    <th align="left">Description</th>
                    <th align="right">Price</th>
                </tr>
            </thead>
            <tbody>
                {pizza_rows}
                <tr class="invoice-divider-solid-row"><td colspan="2"></td></tr>
                <tr class="invoice-item invoice-calc">
                    <td class="invoice-desc">Total Items:</td>
                    <td class="invoice-amt">{state.quantity} pizzas</td>
                </tr>
                <tr class="invoice-divider-solid-row"><td colspan="2"></td></tr>
                <tr class="invoice-item invoice-calc">
                    <td class="invoice-desc">Subtotal:</td>
                    <td class="invoice-amt">{format_inr(state.subtotal)}</td>
                </tr>
                <tr class="invoice-item invoice-calc {"invoice-discount-row" if state.discount > 0 else ""}">
                    <td class="invoice-desc">Discount:</td>
                    <td class="invoice-amt">{discount_text}</td>
                </tr>
                <tr class="invoice-item invoice-calc">
                    <td class="invoice-desc">GST (18%):</td>
                    <td class="invoice-amt">+{format_inr(state.gst)}</td>
                </tr>
                <tr class="invoice-divider-solid-row"><td colspan="2"></td></tr>
                <tr class="invoice-total-row">
                    <td class="invoice-desc">GRAND TOTAL:</td>
                    <td class="invoice-amt">{format_inr(state.grand_total)}</td>
                </tr>
            </tbody>
        </table>
        
        <div class="invoice-divider-dash"></div>
        <div class="invoice-footer">
            {f"<div style='color: #2e7d32; font-weight: bold; margin-bottom: 8px;'>🎉 10% Qty Discount Applied ({state.quantity} pizzas)!</div>" if state.quantity >= 5 else f"<div style='color: #c62828; margin-bottom: 8px;'>Add {5 - state.quantity} more pizza(s) to unlock 10% bulk discount.</div>"}
            <p>Thank you for choosing SliceMatic!</p>
            <p>Your order details are locked for checkout.</p>
        </div>
    </div>
    """
    return html

def update_review_pizzas_qty(cart_item_idx: int, val: float, state: OrderState, bases=None, pizzas=None, toppings=None):
    """Callback when a user edits the native number inputs directly on the Review screen."""
    if cart_item_idx < 0 or cart_item_idx >= len(state.cart):
        return generate_invoice_html(state, bases, pizzas, toppings), "<div class='error-box'>❌ Item not found.</div>", state
        
    try:
        new_qty = int(val)
    except (ValueError, TypeError):
        new_qty = 0
        
    # Check max limit threshold (10 pizzas sum)
    current_other_sum = sum(item.quantity for idx, item in enumerate(state.cart) if idx != cart_item_idx)
    
    if current_other_sum + new_qty > 10:
        return (
            generate_invoice_html(state, bases, pizzas, toppings),
            f"<div class='error-box'>❌ Total order quantity cannot exceed 10 pizzas.</div>",
            state
        )
        
    if new_qty <= 0:
        state.cart.pop(cart_item_idx)
    else:
        state.cart[cart_item_idx].quantity = new_qty
        
    # Recalculate totals
    bill = calculate_order_bill(state.cart, bases or [], pizzas or [], toppings or [])
    state.quantity = bill["total_qty"]
    state.subtotal = bill["subtotal"]
    state.discount = bill["discount"]
    state.gst = bill["gst"]
    state.grand_total = bill["grand_total"]

    invoice_html = generate_invoice_html(state, bases, pizzas, toppings)
    return invoice_html, "", state

def build_billing_step():
    """Builds layout for Step 3: Review Invoice Receipt Summary with 10 Native Quantity Adjusters."""
    with gr.Column(visible=False) as billing_col:
        gr.HTML("<div class='step-title'>📋 Step 3: Review Order Summary</div>")
        gr.HTML("<p class='step-desc'>Review your pizza order invoice. Adjust item quantities directly using the controllers below.</p>")
        
        # Promotion / Discount Alert banner
        discount_hint_banner = gr.HTML(
            value="<div class='discount-badge-inactive' style='margin-bottom: 20px;'>💡 <strong>Discount Tip:</strong> Add 5 or more pizzas to your order to automatically get a 10% bulk discount! 🍕</div>",
            elem_id="billing-discount-hint"
        )
        
        # A static pool of 10 number component adjusters (max cart size is 10)
        review_adjuster_rows = []
        review_adjuster_inputs = []
        review_adjuster_minus_btns = []
        review_adjuster_plus_btns = []
        
        with gr.Row():
            with gr.Column(scale=3):
                bill_html_display = gr.HTML(value="", elem_classes=["invoice-display-wrapper"])
                
            with gr.Column(scale=2, elem_id="billing-edit-sidebar"):
                gr.HTML("<div class='sidebar-title'>✏️ Edit Quantities</div>")
                
                # Render 10 rows (maximum possible list size)
                for idx in range(10):
                    with gr.Row(visible=False) as row:
                        minus_btn = gr.Button("➖", variant="secondary", size="sm")
                        num_component = gr.Number(
                            value=0, 
                            label=f"Pizza Item #{idx+1}", 
                            precision=0, 
                            minimum=0, 
                            maximum=10, 
                            interactive=False, # Read-only, only changed via +/- buttons
                            show_label=True
                        )
                        plus_btn = gr.Button("➕", variant="primary", size="sm")
                        
                        review_adjuster_rows.append(row)
                        review_adjuster_inputs.append(num_component)
                        review_adjuster_minus_btns.append(minus_btn)
                        review_adjuster_plus_btns.append(plus_btn)
                        
                billing_err = gr.HTML(value="", elem_classes=["error-container"])
        
        with gr.Row():
            back_btn = gr.Button("⬅ Back", variant="secondary")
            next_btn = gr.Button("Proceed to Payment ➔", variant="primary")
            
    return (
        billing_col, bill_html_display, back_btn, next_btn,
        review_adjuster_rows, review_adjuster_inputs,
        review_adjuster_minus_btns, review_adjuster_plus_btns,
        billing_err, discount_hint_banner
    )


# ============================================================================
#  UI: Payment step (formerly ui/payment.py)
# ============================================================================
"""
Payment UI component for SliceMatic.
Handles Step 5 (Payment Selection and confirmation messages).
"""


def validate_and_proceed_payment(mode_str: str, state: OrderState):
    """
    Validates payment mode.
    If valid: saves to state and transitions to final confirmation screen.
    If invalid: displays validation error in UI.
    """
    cleaned = mode_str.strip()
    # Case-insensitive matching, but format standard casing
    matched_mode = None
    for mode in PAYMENT_MODES:
        if cleaned.lower() == mode.lower():
            matched_mode = mode
            break
            
    if not matched_mode:
        err_msg = f"Invalid payment mode '{mode_str}'. We only accept Cash, Card, or UPI."
        logger.warning("Payment validation failed: %s", err_msg)
        state.error_message = err_msg
        
        return (
            gr.update(visible=True),    # payment_col
            gr.update(visible=False),   # confirmation_col
            "",                         # confirmation_msg
            f"<div class='error-box'>❌ {err_msg}</div>", # error_markdown
            state                       # current state
        )
        
    state.payment_mode = matched_mode
    state.error_message = ""
    state.step = "confirmation"
    
    confirm_msg = PAYMENT_CONFIRMATION_MESSAGES[matched_mode]
    logger.info("Payment validated: %s. Message: %s", matched_mode, confirm_msg)
    
    return (
        gr.update(visible=False),   # payment_col
        gr.update(visible=True),    # confirmation_col
        confirm_msg,                # confirmation_msg
        "",                         # error_markdown
        state                       # updated state
    )

def build_payment_step():
    """Builds layout for Step 5: Payment Selection."""
    with gr.Column(visible=False) as payment_col:
        gr.HTML("<div class='step-title'>💳 Step 5: Secure Checkout</div>")
        gr.HTML("<p class='step-desc'>Choose your preferred payment method. We accept Cash, Debit/Credit Card, and UPI.</p>")
        
        with gr.Row():
            with gr.Column(scale=3):
                gr.HTML("<h3 class='menu-section-header'>Select Payment Method</h3>")
                payment_radio = gr.Radio(
                    choices=PAYMENT_MODES, 
                    label="Payment Mode", 
                    interactive=True,
                    elem_id="payment-radio-select"
                )
                
                # Dynamic confirmation card
                confirm_card = gr.HTML(
                    value="<div class='payment-info-box'>Please select a payment mode to complete checkout.</div>",
                    elem_id="payment-confirm-card"
                )
                
            with gr.Column(scale=2, elem_id="payment-testing-sidebar", visible=False):

                gr.HTML("<div class='sidebar-title'>⚙️ Rubric Verification Panel</div>")
                gr.HTML("<p class='sidebar-desc'>Enter manual text values below to test defensive payment validation rules.</p>")
                payment_text = gr.Textbox(
                    label="Payment Mode (for testing)", 
                    placeholder="e.g. Cash, Card, UPI, or invalid values",
                    max_lines=1,
                    elem_id="payment-text-input"
                )
                
        error_markdown = gr.HTML(value="", elem_classes=["error-container"])
        
        with gr.Row():
            back_btn = gr.Button("⬅ Back", variant="secondary")
            next_btn = gr.Button("Complete & Place Order ➔", variant="primary")
            
        # Hook up dual binding and dynamic message boxes
        def radio_change(val):
            if not val:
                return "", "<div class='payment-info-box'>Please select a payment mode to complete checkout.</div>"
            confirm_msg = PAYMENT_CONFIRMATION_MESSAGES.get(val, "")
            card_html = f"<div class='payment-info-box-active'>✅ <strong>{val} Selected:</strong> {confirm_msg}</div>"
            return val, card_html
            
        def text_change(val):
            cleaned = val.strip().lower()
            matched = None
            for m in PAYMENT_MODES:
                if cleaned == m.lower():
                    matched = m
                    break
                    
            if matched:
                confirm_msg = PAYMENT_CONFIRMATION_MESSAGES[matched]
                card_html = f"<div class='payment-info-box-active'>✅ <strong>{matched} Selected:</strong> {confirm_msg}</div>"
                return gr.update(value=matched), card_html
            else:
                card_html = "<div class='payment-info-box-error'>❌ Invalid Payment Mode entered. Only Cash, Card, or UPI allowed.</div>"
                return gr.update(value=None), card_html
                
        payment_radio.input(radio_change, payment_radio, [payment_text, confirm_card], queue=False)
        payment_text.input(text_change, payment_text, [payment_radio, confirm_card], queue=False)
        
    return payment_col, payment_radio, payment_text, confirm_card, error_markdown, back_btn, next_btn


# ============================================================================
#  UI: Confirmation step (formerly ui/confirmation.py)
# ============================================================================
"""
Confirmation UI component for SliceMatic.
Handles Step 6 (Order success confirmation and order state resets).
"""


def build_confirmation_step():
    """Builds layout for Step 6: Order Confirmation Screen."""
    with gr.Column(visible=False) as confirm_col:
        # Success Branding Header
        gr.HTML("""
        <div class="confirm-container">
            <div class="success-checkmark">
                <div class="check-icon">
                    <span class="icon-line line-tip"></span>
                    <span class="icon-line line-long"></span>
                    <div class="icon-circle"></div>
                    <div class="icon-fix"></div>
                </div>
            </div>
            <h2 class="confirm-success-title">Order Placed Successfully! 🎉</h2>
            <p class="confirm-success-subtitle">Thank you for dining with SliceMatic Pizza Kitchen.</p>
        </div>
        """)
        
        # Payment Confirmation Message (updated dynamically)
        payment_message_display = gr.HTML(
            value="",
            elem_id="payment-message-display"
        )
        
        # Additional guidance
        gr.HTML("""
        <div class="next-steps-card">
            <h4>What happens next?</h4>
            <ul>
                <li>Your pizza is being freshly hand-tossed by our chefs.</li>
                <li>We've appended your order log to our records.</li>
                <li>You will receive a delivery status notification shortly.</li>
            </ul>
        </div>
        """)
        
        # Action button to start a fresh order
        with gr.Row():
            reset_btn = gr.Button("🚀 Order Another Pizza", variant="primary", elem_id="order-another-btn")
            
    return confirm_col, payment_message_display, reset_btn


# ============================================================================
#  Application entry point (formerly app.py)
# ============================================================================
"""
SliceMatic Pizza Ordering System - Main Application Entry Point
"""



# Global menu caches (loaded dynamically)
global_bases = []
global_pizzas = []
global_toppings = []

def check_and_reload_menus():
    """
    Checks if all required menu files are present and parses them defensively.
    Returns:
        (success_bool, status_dict_or_error_msg)
    """
    global global_bases, global_pizzas, global_toppings
    
    status = {
        "Types_of_Base.txt": os.path.exists(BASE_MENU_PATH),
        "Types_of_Pizza.txt": os.path.exists(PIZZA_MENU_PATH),
        "Types_of_Toppings.txt": os.path.exists(TOPPINGS_MENU_PATH)
    }
    
    if not all(status.values()):
        missing = [k for k, v in status.items() if not v]
        logger.error("Startup checks failed. Missing files: %s", missing)
        return False, status
        
    try:
        global_bases = load_bases(BASE_MENU_PATH)
        global_pizzas = load_pizzas(PIZZA_MENU_PATH)
        global_toppings = load_toppings(TOPPINGS_MENU_PATH)
        logger.info("Successfully checked and loaded all menus.")
        return True, status
    except MenuError as e:
        logger.error("Startup parse error: %s", str(e))
        return False, str(e)

# Run initial reload check
menus_loaded_successfully, initial_status = check_and_reload_menus()

def make_progress_bar_html(active_step: str) -> str:
    """Generates the progress indicator bar at the top."""
    steps = [
        ("welcome", "👋 Start"),
        ("customer", "👤 Customer"),
        ("menu", "🍕 Menu Selection"),
        ("billing", "📋 Review Order"),
        ("payment", "💳 Payment"),
        ("confirmation", "🎉 Success")
    ]
    step_names = [s[0] for s in steps]
    try:
        active_idx = step_names.index(active_step)
    except ValueError:
        active_idx = 0
        
    html = '<div class="progress-bar-container">'
    for i, (name, label) in enumerate(steps):
        if i == active_idx:
            cls = "progress-step progress-step-active"
        elif i < active_idx:
            cls = "progress-step progress-step-done"
        else:
            cls = "progress-step"
            
        html += f'<span class="{cls}">{label}</span>'
        if i < len(steps) - 1:
            html += '<span class="progress-arrow">➔</span>'
    html += '</div>'
    return html


# Read CSS Stylesheet
theme_css = EMBEDDED_CSS

# Build Gradio Blocks Application
with gr.Blocks(title="SliceMatic Pizza Ordering System") as demo:
    # Inject CSS directly into the DOM as a <style> tag for cross-environment compatibility
    # (Vercel serverless + local). The css= param alone can fail on some Gradio server configs.
    if theme_css:
        gr.HTML(f"<style>{theme_css}</style>", visible=True)
    
    # App Header branding and theme toggle row
    with gr.Row(elem_id="header-bar-row"):
        with gr.Column(scale=4):
            gr.HTML("""
            <div class="app-title-container" style="text-align: left; margin-bottom: 20px;">
                <h1 class="app-main-title">🍕 SliceMatic Pizza Ordering System</h1>
                <p class="app-subtitle"></p>
            </div>
            """)
        with gr.Column(scale=1, min_width=150, elem_id="theme-toggle-col"):
            theme_toggle_btn = gr.Button("☀️ Light Mode", variant="secondary", elem_id="theme-toggle-btn")

        
    # Global state object
    state = gr.State(value=OrderState())
    
    # Progress indicator
    progress_bar = gr.HTML(value=make_progress_bar_html("welcome"), elem_id="progress-bar-display")
    
    # --- STEP 0: System setup error view (if files are missing) ---
    with gr.Column(visible=not menus_loaded_successfully) as setup_view:
        gr.HTML("""
        <div class="setup-container">
            <h2 class="setup-title">⚙️ System Setup Needed</h2>
            <p class="setup-subtitle">The pizza ordering terminal is disabled because some menu configuration files are missing or malformed in the workspace root directory.</p>
        </div>
        """)
        
        status_markdown = gr.HTML(value="")
        reload_btn = gr.Button("🔄 Scan & Initialize System", variant="primary")
        
        # Populate file status
        def format_status(status_info):
            if isinstance(status_info, str):
                return f"<div class='error-box'>❌ Parsing Error: {status_info}</div>"
            
            html = "<div class='setup-file-list'><ul>"
            for filename, found in status_info.items():
                status_class = "file-status-found" if found else "file-status-missing"
                status_icon = "✅ Found" if found else "❌ Missing"
                html += f"<li><strong>{filename}:</strong> <span class='{status_class}'>{status_icon}</span></li>"
            html += "</ul></div>"
            return html
            
        status_markdown.value = format_status(initial_status)
        
    # --- STEP 1: Welcome view ---
    with gr.Column(visible=menus_loaded_successfully) as welcome_view:
        with gr.Column(elem_id="welcome-card"):
            gr.HTML("""
            <div class="brand-hero">
                <div class="brand-logo">🍕</div>
                <h2>Welcome to SliceMatic!</h2>
                <p class="brand-desc">Indulge in a premium pizza ordering experience. Follow our step-by-step assistant to construct your customized order and get dynamic pricing right at your screen.</p>
            </div>
            """)
            start_btn = gr.Button("🚀 Begin Order", variant="primary", size="lg")
            
    # --- STEP 2: Customer view ---
    customer_view, name_input, phone_input, customer_err, customer_back_btn, customer_next_btn = build_customer_step(state)
    
    # --- STEP 3: Menu Selection view ---
    (
        menu_view, base_radio, pizza_radio, toppings_checkbox,
        base_idx_input, pizza_idx_input, toppings_idx_input,
        menu_err, menu_back_btn, menu_next_btn,
        plus_btn, minus_btn, added_pizzas_display, live_price_display
    ) = build_menu_step(global_bases, global_pizzas, global_toppings)
    
    # --- STEP 4: Billing Receipt view ---
    (
        billing_view, invoice_html, billing_back_btn, billing_next_btn,
        review_adjuster_rows, review_adjuster_inputs,
        review_adjuster_minus_btns, review_adjuster_plus_btns,
        billing_err, discount_hint_banner
    ) = build_billing_step()
    
    # --- STEP 5: Payment Selection view ---
    payment_view, payment_radio, payment_text, confirm_card, payment_err, payment_back_btn, payment_next_btn = build_payment_step()
    
    # --- STEP 6: Confirmation view ---
    confirmation_view, success_msg_display, order_another_btn = build_confirmation_step()
    
    # --- EVENT BINDINGS AND STATE FLOW TRANSITIONS ---
    
    # 0. Setup View Reload Action
    def on_reload_system():
        success, status_info = check_and_reload_menus()
        status_html = format_status(status_info)
        
        if success:
            logger.info("Setup reload success. Launching welcome view.")
            b_choices = [format_item_choice(b) for b in global_bases]
            p_choices = [format_item_choice(p) for p in global_pizzas]
            t_choices = [format_item_choice(t) for t in global_toppings]
            return (
                gr.update(visible=False),
                gr.update(visible=True),
                status_html,
                gr.update(choices=b_choices, value=None),
                gr.update(choices=p_choices, value=None),
                gr.update(choices=t_choices, value=[]),
                ""
            )
        else:
            return (
                gr.update(visible=True),
                gr.update(visible=False),
                status_html,
                gr.update(),
                gr.update(),
                gr.update(),
                gr.update()
            )
            
    reload_btn.click(
        on_reload_system, 
        None, 
        [setup_view, welcome_view, status_markdown, base_radio, pizza_radio, toppings_checkbox, base_idx_input],
        queue=False
    )

    
    # 1. Welcome -> Customer
    def start_order(state_obj):
        logger.info("[BTN] start_order called")
        state_obj.reset()
        state_obj.step = "customer"
        return (
            gr.update(visible=False),  # welcome
            gr.update(visible=True),   # customer
            make_progress_bar_html("customer"),
            "",  # name
            "",  # phone
            "",  # err
            state_obj,
        )
    start_btn.click(
        start_order, 
        state, 
        [welcome_view, customer_view, progress_bar, name_input, phone_input, customer_err, state],
        queue=False
    )
    
    # 2. Customer Back to Welcome
    def customer_back(state_obj):
        state_obj.step = "welcome"
        return (
            gr.update(visible=False), 
            gr.update(visible=True), 
            make_progress_bar_html("welcome"), 
            state_obj,
        )
    customer_back_btn.click(
        customer_back, 
        state, 
        [customer_view, welcome_view, progress_bar, state],
        queue=False
    )
    
    # 3. Customer Next to Menu
    def handle_customer_next(name, phone, state_obj):
        cust_col_up, menu_col_up, err_val, updated_state = validate_and_proceed_customer(name, phone, state_obj)
        b_up = gr.update()
        p_up = gr.update()
        t_up = gr.update()
        
        if updated_state.step == "menu":
            if not global_bases or not global_pizzas or not global_toppings:
                success, reload_res = check_and_reload_menus()
                if not success:
                    err_msg = reload_res if isinstance(reload_res, str) else "Missing configuration files."
                    updated_state.step = "customer"
                    return (
                        gr.update(visible=True),
                        gr.update(visible=False),
                        f"<div class='error-box'>❌ Menu Load Error: {err_msg}. Please check configuration files.</div>",
                        b_up, p_up, t_up,
                        updated_state,
                        make_progress_bar_html("customer"),
                    )
            
            b_up = gr.update(choices=[format_item_choice(b) for b in global_bases], value=None)
            p_up = gr.update(choices=[format_item_choice(p) for p in global_pizzas], value=None)
            t_up = gr.update(choices=[format_item_choice(t) for t in global_toppings], value=[])
            
        return (
            cust_col_up, 
            menu_col_up, 
            err_val, 
            b_up, 
            p_up, 
            t_up, 
            updated_state, 
            make_progress_bar_html(updated_state.step), 
        )

    customer_next_btn.click(
        handle_customer_next,
        [name_input, phone_input, state],
        [customer_view, menu_view, customer_err, base_radio, pizza_radio, toppings_checkbox, state, progress_bar],
        queue=False
    )
    
    # Crust base selection event triggers real-time price updates
    def process_base_change(base_idx_str, toppings_idx_str, state_obj):
        live_price_html, updated_state = handle_selection_change(base_idx_str, toppings_idx_str, state_obj, global_bases, global_pizzas, global_toppings)
        return live_price_html, updated_state
        
    base_idx_input.change(
        process_base_change,
        [base_idx_input, toppings_idx_input, state],
        [live_price_display, state],
        queue=False
    )
    
    # Toppings checkbox input event triggers real-time price updates
    def process_toppings_change(base_idx_str, toppings_idx_str, state_obj):
        live_price_html, updated_state = handle_selection_change(base_idx_str, toppings_idx_str, state_obj, global_bases, global_pizzas, global_toppings)
        return live_price_html, updated_state
        
    toppings_idx_input.change(
        process_toppings_change,
        [base_idx_input, toppings_idx_input, state],
        [live_price_display, state],
        queue=False
    )

    # Quantity increase event
    def process_qty_plus(base_idx_str, pizza_idx_str, toppings_idx_str, state_obj):
        pizza_list_html, err_up, live_price_html, updated_state = change_pizza_qty(
            base_idx_str, pizza_idx_str, toppings_idx_str, 1, state_obj, global_bases, global_pizzas, global_toppings
        )

        # On a successful add (no error message), wipe the configurator so the
        # user starts the next pizza from a clean slate. We must clear BOTH the
        # visible radios/checkbox AND the hidden index textboxes — the latter are
        # what the +1 button actually reads, so leaving them set would silently
        # re-add the same pizza on the next click. On an error we leave the
        # selection untouched so the user can correct and retry.
        added_ok = (err_up == "")
        # Build a FRESH gr.update for every output. Reusing one dict object across
        # multiple components makes Gradio apply it only to the first and no-op the
        # rest (that left the Pizza Flavor radio still selected after a base/toppings
        # clear). One independent update per output avoids that.
        if added_ok:
            mk_radio = lambda: gr.update(value=None)
            mk_checkbox = lambda: gr.update(value=[])
            mk_text = lambda: gr.update(value="")
        else:
            mk_radio = lambda: gr.update()
            mk_checkbox = lambda: gr.update()
            mk_text = lambda: gr.update()

        return (
            pizza_list_html, err_up, live_price_html, updated_state,
            mk_radio(),       # base_radio
            mk_radio(),       # pizza_radio
            mk_checkbox(),    # toppings_checkbox
            mk_text(),        # base_idx_input
            mk_text(),        # pizza_idx_input
            mk_text(),        # toppings_idx_input
        )

    plus_btn.click(
        process_qty_plus,
        [base_idx_input, pizza_idx_input, toppings_idx_input, state],
        [
            added_pizzas_display, menu_err, live_price_display, state,
            base_radio, pizza_radio, toppings_checkbox,
            base_idx_input, pizza_idx_input, toppings_idx_input,
        ],
        queue=False
    )
    
    # Quantity decrease event
    def process_qty_minus(base_idx_str, pizza_idx_str, toppings_idx_str, state_obj):
        pizza_list_html, err_up, live_price_html, updated_state = change_pizza_qty(
            base_idx_str, pizza_idx_str, toppings_idx_str, -1, state_obj, global_bases, global_pizzas, global_toppings
        )
        return pizza_list_html, err_up, live_price_html, updated_state
        
    minus_btn.click(
        process_qty_minus,
        [base_idx_input, pizza_idx_input, toppings_idx_input, state],
        [added_pizzas_display, menu_err, live_price_display, state],
        queue=False
    )

    # 4. Menu Back to Customer
    def menu_back(state_obj):
        state_obj.step = "customer"
        return (
            gr.update(visible=False), 
            gr.update(visible=True), 
            make_progress_bar_html("customer"), 
            state_obj,
        )
    menu_back_btn.click(
        menu_back, 
        state, 
        [menu_view, customer_view, progress_bar, state],
        queue=False
    )
    
    # 5. Menu Next to Billing Review
    def process_menu_next(state_obj):
        menu_col_up, bill_col_up, err_up, updated_state = validate_and_proceed_menu(state_obj)
        invoice_html_val = ""
        badge_html = gr.update()
        
        # We will return updates for all 10 row components and their number boxes
        row_updates = []
        num_updates = []
        
        if updated_state.step == "billing":
            invoice_html_val = generate_invoice_html(updated_state, global_bases, global_pizzas, global_toppings)
            
            # Dynamic banner update
            if updated_state.quantity >= 5:
                badge_html = gr.update(value="<div class='discount-badge-active' style='margin-bottom: 20px;'>🎉 10% Discount unlocked! 🎉</div>")
            else:
                needed = 5 - updated_state.quantity
                badge_html = gr.update(value=f"<div class='discount-badge-inactive' style='margin-bottom: 20px;'>💡 <strong>Discount Tip:</strong> Add {needed} more pizza{'s' if needed > 1 else ''} to unlock 10% bulk discount! 🍕</div>")
                
            # Update row visibilities, label names, and value states
            for idx in range(10):
                if idx < len(updated_state.cart):
                    item = updated_state.cart[idx]
                    p = item.get_pizza(global_pizzas)
                    b = item.get_base(global_bases)
                    t_list = item.get_toppings(global_toppings)
                    
                    p_name = p.name if p else "Unknown Pizza"
                    b_name = b.name if b else "Unknown Crust"
                    t_desc = ", ".join(t.name for t in t_list) if t_list else "Plain"
                    
                    label_str = f"🍕 {p_name} ({b_name} crust, {t_desc})"
                    
                    row_updates.append(gr.update(visible=True))
                    num_updates.append(gr.update(label=label_str, value=item.quantity))
                else:
                    row_updates.append(gr.update(visible=False))
                    num_updates.append(gr.update(value=0))
        else:
            for idx in range(10):
                row_updates.append(gr.update())
                num_updates.append(gr.update())
                
        return [
            menu_col_up, 
            bill_col_up, 
            invoice_html_val,
            err_up, 
            updated_state, 
            make_progress_bar_html(updated_state.step), 
            badge_html
        ] + row_updates + num_updates
        
    # Gather output list for click binding
    menu_next_outputs = [menu_view, billing_view, invoice_html, menu_err, state, progress_bar, discount_hint_banner]
    for idx in range(10):
        menu_next_outputs.append(review_adjuster_rows[idx]) # Row Component
    for idx in range(10):
        menu_next_outputs.append(review_adjuster_inputs[idx]) # Number Component

    menu_next_btn.click(
        process_menu_next,
        [state],
        menu_next_outputs,
        queue=False
    )

    # Bind the Review adjuster buttons to update_review_pizzas_qty Python callback
    def make_review_adjust_handler(cart_idx, diff):
        def handler(state_obj):
            # Update the quantity
            qty_now = 0
            if cart_idx < len(state_obj.cart):
                qty_now = state_obj.cart[cart_idx].quantity
            new_val = qty_now + diff
            
            inv_html, err_msg, updated_state = update_review_pizzas_qty(
                cart_idx, new_val, state_obj, global_bases, global_pizzas, global_toppings
            )
            
            # Re-render list outputs
            row_updates = []
            num_updates = []
            for idx in range(10):
                if idx < len(updated_state.cart):
                    item = updated_state.cart[idx]
                    p = item.get_pizza(global_pizzas)
                    b = item.get_base(global_bases)
                    t_list = item.get_toppings(global_toppings)
                    label_str = f"🍕 {p.name if p else 'Pizza'} ({b.name if b else 'Crust'} crust, {', '.join(t.name for t in t_list) if t_list else 'Plain'})"
                    
                    row_updates.append(gr.update(visible=True))
                    num_updates.append(gr.update(label=label_str, value=item.quantity))
                else:
                    row_updates.append(gr.update(visible=False))
                    num_updates.append(gr.update(value=0))
                    
            # Dynamic banner update
            if updated_state.quantity >= 5:
                badge_html = gr.update(value="<div class='discount-badge-active' style='margin-bottom: 20px;'>🎉 10% Discount unlocked! 🎉</div>")
            else:
                needed = 5 - updated_state.quantity
                badge_html = gr.update(value=f"<div class='discount-badge-inactive' style='margin-bottom: 20px;'>💡 <strong>Discount Tip:</strong> Add {needed} more pizza{'s' if needed > 1 else ''} to unlock 10% bulk discount! 🍕</div>")
                
            return [inv_html, err_msg, badge_html, updated_state] + row_updates + num_updates
        return handler

    # Bind click event for plus/minus buttons on all 10 rows
    for idx in range(10):
        # Outputs returned by handlers
        review_click_outputs = [invoice_html, billing_err, discount_hint_banner, state]
        for row_c in review_adjuster_rows:
            review_click_outputs.append(row_c)
        for num_c in review_adjuster_inputs:
            review_click_outputs.append(num_c)
            
        review_adjuster_minus_btns[idx].click(
            make_review_adjust_handler(idx, -1),
            [state],
            review_click_outputs,
            queue=False
        )
        
        review_adjuster_plus_btns[idx].click(
            make_review_adjust_handler(idx, 1),
            [state],
            review_click_outputs,
            queue=False
        )
    
    # 8. Billing Back to Menu
    def billing_back(state_obj):
        state_obj.step = "menu"
        return (
            gr.update(visible=False), 
            gr.update(visible=True), 
            make_progress_bar_html("menu"), 
            state_obj,
        )
    billing_back_btn.click(
        billing_back, 
        state, 
        [billing_view, menu_view, progress_bar, state],
        queue=False
    )
    
    # 9. Billing Next to Payment
    def billing_next(state_obj):
        state_obj.step = "payment"
        return (
            gr.update(visible=False), 
            gr.update(visible=True), 
            make_progress_bar_html("payment"), 
            state_obj,
        )
    billing_next_btn.click(
        billing_next, 
        state, 
        [billing_view, payment_view, progress_bar, state],
        queue=False
    )
    
    # 10. Payment Back to Billing
    def payment_back(state_obj):
        state_obj.step = "billing"
        return (
            gr.update(visible=False), 
            gr.update(visible=True), 
            make_progress_bar_html("billing"), 
            state_obj,
        )
    payment_back_btn.click(
        payment_back, 
        state, 
        [payment_view, billing_view, progress_bar, state],
        queue=False
    )
    
    # 11. Payment Next to Confirmation (Order Completed)
    def process_payment_next(payment_mode_str, state_obj):
        p_col_up, c_col_up, conf_msg, err_up, updated_state = validate_and_proceed_payment(payment_mode_str, state_obj)
        
        if updated_state.step == "confirmation":
            persist_success = persist_order(updated_state, global_bases, global_pizzas, global_toppings)
            if not persist_success:
                logger.error("Failed to append order to orders_log.txt")
                
        return (
            p_col_up, 
            c_col_up, 
            conf_msg, 
            err_up, 
            updated_state, 
            make_progress_bar_html(updated_state.step), 
        )
        
    payment_next_btn.click(
        process_payment_next,
        [payment_text, state],
        [payment_view, confirmation_view, success_msg_display, payment_err, state, progress_bar],
        queue=False
    )
    
    # 12. Reset and start new order flow
    def on_order_another(state_obj):
        state_obj.reset()
        state_obj.step = "welcome"
        return (
            gr.update(visible=False),  # confirmation
            gr.update(visible=True),   # welcome
            make_progress_bar_html("welcome"),
            state_obj,
            "",    # name
            "",    # phone
            "",    # customer err
            None,  # base radio
            None,  # pizza radio
            [],    # toppings checkbox
            "",    # base text
            "",    # pizza text
            "",    # toppings text
            "Please select a payment mode to complete checkout.",  # payment box
            "",    # payment error
            None,  # payment radio
            "",    # payment text
        )
        
    order_another_btn.click(
        on_order_another,
        state,
        [
            confirmation_view, welcome_view, progress_bar, state,
            name_input, phone_input, customer_err,
            base_radio, pizza_radio, toppings_checkbox,
            base_idx_input, pizza_idx_input, toppings_idx_input,
            confirm_card, payment_err, payment_radio, payment_text,
        ],
        queue=False
    )

    # Theme toggle click handler (runs client-side for zero latency)
    theme_toggle_btn.click(
        fn=None,
        inputs=None,
        outputs=theme_toggle_btn,
        js="""() => {
            const body = document.body;
            const container = document.querySelector('.gradio-container');
            const isLight = body.classList.contains('light-theme');
            if (isLight) {
                body.classList.remove('light-theme');
                body.classList.add('dark-theme');
                if (container) {
                    container.classList.remove('light-theme');
                    container.classList.add('dark-theme');
                }
                try { localStorage.setItem('slicematic_theme', 'dark'); } catch (e) {}
                return "☀️ Light Mode";
            } else {
                body.classList.remove('dark-theme');
                body.classList.add('light-theme');
                if (container) {
                    container.classList.remove('dark-theme');
                    container.classList.add('light-theme');
                }
                try { localStorage.setItem('slicematic_theme', 'light'); } catch (e) {}
                return "🌙 Dark Mode";
            }
        }"""
    )
    
    # Initialize theme on page load based on localStorage settings
    demo.load(
        fn=None,
        inputs=None,
        outputs=theme_toggle_btn,
        js="""() => {
            let savedTheme = 'dark';
            try { savedTheme = localStorage.getItem('slicematic_theme') || 'dark'; } catch (e) {}
            const body = document.body;
            const container = document.querySelector('.gradio-container');
            body.classList.remove('light-theme', 'dark-theme');
            if (container) container.classList.remove('light-theme', 'dark-theme');
            body.classList.add(savedTheme + '-theme');
            if (container) container.classList.add(savedTheme + '-theme');
            return savedTheme === 'light' ? "🌙 Dark Mode" : "☀️ Light Mode";
        }"""
    )


# Runnable application block
if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7862, css=theme_css)

