#!/usr/bin/env python3
"""
Test Application for EFK Stack
This application generates structured JSON logs that are collected by Fluentd
and forwarded to Elasticsearch for visualization in Kibana.
Also exposes Prometheus metrics for monitoring.
"""

import json
import logging
import os
import sys
import time
import traceback
from datetime import datetime
from prometheus_client import Counter, Histogram, start_http_server

# Import Fluentd sender
# Note: IDE may show "Unresolved reference" warning if fluent-logger is not installed locally
# This is expected - the package will be installed in the Docker container
try:
    from fluent.sender import FluentSender
except ImportError:
    # Fallback for local development (install with: pip install fluent-logger)
    # In Docker, this import will succeed
    FluentSender = None

# Configure Fluentd sender
# Connect to Fluentd service on port 24224
FLUENTD_HOST = os.getenv('FLUENTD_HOST', 'fluentd')
FLUENTD_PORT = int(os.getenv('FLUENTD_PORT', 24224))

# Prometheus metrics
REQUESTS = Counter("app_requests_total", "Total requests")
ERRORS = Counter("app_errors_total", "Total errors")
LATENCY = Histogram("app_request_latency_seconds", "Request latency")

# Log counter for tracking iterations
log_counter = 0


if FluentSender:
    fluent_logger = FluentSender('app', host=FLUENTD_HOST, port=FLUENTD_PORT)
else:
    fluent_logger = None

# Also set up Python logging for stdout (for debugging)
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger('app')

def send_log(level, message, extra_data=None):
    """Send log to Fluentd with structured data"""
    log_data = {
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'level': level,
        'message': message,
        'service': 'test-logger-app',
        'version': '1.0.0'
    }
    
    # Add extra fields if provided
    if extra_data:
        log_data.update(extra_data)
    
    # Send to Fluentd with tag 'app.log' (if fluent_logger is available)
    if fluent_logger:
        try:
            fluent_logger.emit('log', log_data)
        except Exception as e:
            # If Fluentd is not available, just log to stdout
            logger.warning(f"Failed to send log to Fluentd: {e}")
    
    # Also log to stdout for debugging
    getattr(logger, level.lower())(message, extra=extra_data)

def simulate_error():
    """Simulate an error with exception handling"""
    try:
        # Intentionally cause an error
        result = 10 / 0
    except ZeroDivisionError as e:
        ERRORS.inc()
        error_data = {
            'error_type': 'ZeroDivisionError',
            'operation': 'division',
            'exception': str(e),
            'stack_trace': traceback.format_exc()
        }
        send_log('ERROR', "Division by zero error occurred", error_data)

def process():
    """Process a single request iteration"""
    global log_counter
    with LATENCY.time():
        REQUESTS.inc()
        
        log_counter += 1
        
        # Log different severity levels
        if log_counter % 10 == 0:
            send_log('CRITICAL', f"Critical log message #{log_counter}", {
                'counter': log_counter,
                'severity': 'critical'
            })
        elif log_counter % 7 == 0:
            send_log('ERROR', f"Error log message #{log_counter}", {
                'counter': log_counter,
                'severity': 'error'
            })
            # Simulate an error every 7th log
            simulate_error()
        elif log_counter % 5 == 0:
            send_log('WARNING', f"Warning log message #{log_counter}", {
                'counter': log_counter,
                'severity': 'warning'
            })
        else:
            send_log('INFO', f"Info log message #{log_counter}", {
                'counter': log_counter,
                'severity': 'info'
            })
        
        # Log debug information occasionally
        if log_counter % 3 == 0:
            send_log('DEBUG', f"Debug log message #{log_counter}", {
                'counter': log_counter,
                'severity': 'debug'
            })

def main():
    send_log('INFO', "Application started")
    
    try:
        while True:
            process()
            time.sleep(3)
            
    except KeyboardInterrupt:
        send_log('INFO', "Application shutting down gracefully", {'reason': 'user_interrupt'})
    except Exception as e:
        error_data = {
            'error_type': type(e).__name__,
            'exception': str(e),
            'stack_trace': traceback.format_exc()
        }
        send_log('CRITICAL', "Unexpected error in main loop", error_data)
        raise
    finally:
        # Close Fluentd connection (if available)
        if fluent_logger:
            try:
                fluent_logger.close()
            except Exception:
                pass

if __name__ == "__main__":
    # Start Prometheus metrics server in background
    start_http_server(9091)
    main()

