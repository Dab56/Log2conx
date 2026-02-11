# TCP Log Viewer

A high-performance web-based tool designed for reverse engineering and analyzing serial protocols over TCP. This tool allows monitoring of two independent TCP connections simultaneously with precise millisecond timestamps.

## Features

- **Dual Connection Monitoring**: Compare data from two different TCP sources side-by-side.
- **Color-Coded Logs**: Automatic color coding (Green/Blue) to distinguish between connections.
- **Dynamic Formatting**: Switch between **ASCII** and **Hex** views in real-time.
- **Microsecond Precision**: Accurate timestamps for packet reception.
- **Reverse Engineering Focus**: Ideal tool for analyzing custom protocols and serial-to-TCP bridges.

## Tech Stack

- **Backend**: Python (FastAPI, asyncio)
- **Frontend**: Vanilla HTML5, CSS3, JavaScript (Vite-ready)
- **Communication**: WebSockets for real-time data streaming

## Getting Started

### Prerequisites

- Python 3.9+
- pip

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Dab56/Log2conx.git
   cd Log2conx
   ```

2. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

### Running the App

1. **Start the Backend server**:
   ```bash
   python main.py
   ```
   The backend will start at `http://localhost:8000`.

2. **Open the Frontend**:
   Simply open `frontend/index.html` in your browser, or serve it using any web server:
   ```bash
   cd ../frontend
   python -m http.server 8080
   ```

### Testing

You can use the included `test_server.py` to simulate a serial device:
```bash
python test_server.py 9001
python test_server.py 9002
```

## License

MIT
