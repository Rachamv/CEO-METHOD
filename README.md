# The CEO Method Platform

A comprehensive, professional-grade Django platform designed for traders. The platform features an advanced paper trading simulator, an AI-powered chart patterns teaching tool, and a suite of tools including the "Six Figure Planner."

## Features

### 📈 Trading Terminal & Simulator
- **Real-time Data**: Integrated with **Twelve Data** for live market data and execution.
- **Technical Indicators**: Utilizes **Alpha Vantage** for real-time technical analysis (RSI, SMA, etc.).
- **Prop-Firm Challenge Enforcement**: Built-in logic to strictly enforce prop-firm rules, including daily drawdown limits, maximum drawdown, and profit targets.
- **Premium Interface**: A sleek, dark-mode, TradingView-style trading terminal designed for an immersive experience.

### 🤖 Chart Patterns AI
- **AI-Powered Learning**: Integrates with Google Gemini (1.5/2.5) to provide complete, non-truncated teaching notes and analyses on various chart patterns.
- **Interactive Academy**: Users can learn and interact with the AI directly from the academy dashboard.

### 💼 Six Figure Planner
- **Financial Projections**: A dedicated planning tool designed to help users calculate and visualize their path to funding and withdrawals.
- **Prop Firm Integration**: Specialized planners for personal finance and prop firm challenge tracking.

### 🔐 Security & Authentication
- **Email-Only Auth**: A streamlined, secure, email-based registration and login system.
- **Secure AI Backend**: A robust backend proxy to securely communicate with AI models without exposing API credentials to the client.

## Technology Stack
- **Backend**: Django, Python, SQLite (configurable for production)
- **Frontend**: HTML5, Vanilla CSS, JavaScript (Dynamic UI & Micro-animations)
- **APIs**: Twelve Data (Market Data), Alpha Vantage (Technical Indicators), Google Gemini (AI integration)

## Getting Started

### Prerequisites
- Python 3.10+
- `pip` package manager

### Installation

1. **Clone the repository:**
   ```bash
   git clone <your-github-repo-url>
   cd ceo-plan
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

## License
This project is proprietary and intended for use within "The CEO Method".
