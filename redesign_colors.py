from pathlib import Path

css = r"""
* {
    box-sizing: border-box;
}

body {
    background: #080d0a !important;
    color: #f5fff8 !important;
}

/* Header */
header {
    background: #0b120e !important;
    color: #ffffff !important;
    border-bottom: 1px solid #183526;
}

header small {
    color: #a8b9ae !important;
}

header h3 {
    color: #ffffff !important;
}

.avatar {
    background: linear-gradient(135deg,#087b46,#00d879) !important;
    color: #ffffff !important;
    border: 2px solid #48e99b;
}

.header-icons span,
.header-icons a {
    color: #20d985 !important;
}

/* Demo label */
.demo-label {
    background: #10251a !important;
    color: #38e99a !important;
    border: 1px solid #1d7045;
    border-radius: 20px;
}

/* Balance card */
.balance-card {
    background: linear-gradient(135deg,#063b25,#087b49,#05a866) !important;
    color: #ffffff !important;
    border: 1px solid #20d985;
    box-shadow: 0 8px 30px #00d87920;
}

.balance-card h1 {
    color: #ffffff !important;
}

.balance-card a {
    color: #e6fff0 !important;
}

/* Quick action cards */
.quick-actions {
    background: #0b120e !important;
    border: 1px solid #1b3827;
    border-radius: 20px;
}

.action {
    color: #f4fff8 !important;
}

.action-icon {
    background: #123b27 !important;
    color: #48e99b !important;
    border: 1px solid #246d45;
    border-radius: 16px;
}

/* Email information card */
.email-card {
    background: #101a14 !important;
    color: #ffffff !important;
    border: 1px solid #1e5134;
    border-radius: 18px;
}

.email-card h3 {
    color: #ffffff !important;
}

.email-card p {
    color: #b5c8bb !important;
}

.email-icon {
    background: #143c29 !important;
    color: #42e99b !important;
}

/* Services */
.services {
    background: #0b120e !important;
    border: 1px solid #1b3827;
    border-radius: 20px;
}

.service {
    color: #f4fff8 !important;
}

.service div {
    background: #142d20 !important;
    color: #42e99b !important;
    border-radius: 15px;
}

/* Rewards */
.task-card {
    background: linear-gradient(135deg,#10251a,#123d28) !important;
    color: #ffffff !important;
    border: 1px solid #26814d;
    border-radius: 20px;
}

.task-card h3 {
    color: #ffffff !important;
}

.task-card p {
    color: #c4d9cb !important;
}

.task-card hr {
    border-color: #315b41 !important;
}

.task-emoji {
    background: #25452e !important;
    border-radius: 15px;
}

.task-card button {
    background: #08ad68 !important;
    color: #ffffff !important;
    border: none;
    border-radius: 20px;
    padding: 11px 18px;
}

/* Promotion */
.promo-card {
    background: #111a14 !important;
    color: #ffffff !important;
    border: 1px solid #1d5836;
    border-radius: 18px;
}

.promo-card h3 {
    color: #ffffff !important;
}

.promo-card p {
    color: #b5c8bb !important;
}

.promo-icon {
    background: #173b27 !important;
    border-radius: 15px;
}

/* Disclaimer */
.disclaimer {
    color: #a0b0a5 !important;
}

/* Bottom navigation */
.bottom-nav {
    background: #080e0a !important;
    border-top: 1px solid #1b3827;
}

.bottom-nav a {
    color: #a1b3a6 !important;
}

.bottom-nav a.active {
    color: #20df88 !important;
}

.bottom-nav a span {
    color: #20df88 !important;
}

/* Small white highlights */
section,
.action,
.service {
    transition: background .2s ease;
}

a {
    -webkit-tap-highlight-color: transparent;
}

@media(max-width:400px) {
    body {
        overflow-x: hidden;
    }
}
"""

Path("static/dashboard.css").write_text(css)
print("Black, green and white dashboard theme installed!")
