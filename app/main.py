"""
Sample application that generates
structured logs and sends them to Logstash.

This application demonstrates:
- Structured JSON logging
- Log forwarding to Logstash via TCP
- Different log levels and contexts
- Health check endpoints
- Simulated business operations
"""

from datetime import datetime, timezone
from typing import Any
import asyncio
import logging
import os
import random
import socket
import time

from fastapi import FastAPI, HTTPException
from pythonjsonlogger import jsonlogger
import uvicorn

GENERATE_LOGS_PATH = "/generate-logs"


class LogstashHandler(logging.Handler):
    """Custom logging handler that sends logs to Logstash via TCP."""

    def __init__(self, host: str = "localhost", port: int = 5044) -> None:
        super().__init__()
        self.host = host
        self.port = port
        self.sock = None
        self._connect()

    def _connect(self) -> None:
        """Establish connection to Logstash."""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            print(f"Connected to Logstash at {self.host}:{self.port}")
        except Exception as e:
            print(f"Failed to connect to Logstash: {e}")
            self.sock = None

    def emit(self, record) -> None:
        """Send log record to Logstash."""
        if not self.sock:
            self._connect()

        if self.sock:
            try:
                # Format the log record as JSON
                log_entry = self.format(record)
                # Add newline for line-delimited JSON
                message = log_entry + "\n"
                self.sock.send(message.encode("utf-8"))
            except Exception as e:
                print(f"Error sending log to Logstash: {e}")
                self.sock = None


def setup_logging() -> logging.Logger:
    """Configure structured logging with Logstash forwarding."""

    # Get Logstash connection details from environment
    logstash_host = os.getenv("LOGSTASH_HOST", "localhost")
    logstash_port = int(os.getenv("LOGSTASH_PORT", "5044"))

    # Create custom formatter for structured logs
    formatter = jsonlogger.JsonFormatter(
        fmt="%(asctime)s %(name)s %(levelname)s %(message)s %(module)s %(funcName)s",  # noqa: E501
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    # Create root logger
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Add console handler for local debugging
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Add Logstash handler for log forwarding
    logstash_handler = LogstashHandler(logstash_host, logstash_port)
    logstash_handler.setFormatter(formatter)
    logger.addHandler(logstash_handler)

    return logger


# Initialize FastAPI app
app = FastAPI(
    title="ELK Stack Demo Application",
    description="Sample app that generates structured logs for ELK stack demo",
    version="1.0.0",
)

# Setup logging
logger = setup_logging()


@app.on_event("startup")
async def startup_event() -> asyncio.Task:
    """Application startup event."""
    logger.info(
        "Application starting up",
        extra={"event": "startup", "service": "demo-app", "version": "1.0.0"},
    )

    # Start background log generation task
    task = asyncio.create_task(generate_background_logs())
    return task


@app.on_event("shutdown")
async def shutdown_event() -> None:
    """Application shutdown event."""
    logger.info(
        "Application shutting down",
        extra={"event": "shutdown", "service": "demo-app"},
    )


@app.get("/")
async def root() -> dict:
    """Root endpoint with basic information."""
    logger.info(
        "Root endpoint accessed",
        extra={"endpoint": "/", "method": "GET", "user_agent": "demo"},
    )

    return {
        "message": "ELK Stack Demo Application",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "endpoints": {
            "health": "/health",
            "logs": GENERATE_LOGS_PATH,
            "error": "/simulate-error",
            "metrics": "/metrics",
        },
    }


@app.get("/health")
async def health_check() -> dict[str, Any]:
    """Health check endpoint."""
    logger.info(
        "Health check performed",
        extra={
            "endpoint": "/health",
            "status": "healthy",
            "checks": {"database": "ok", "external_api": "ok", "memory": "ok"},
        },
    )

    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "uptime": time.time(),
        "version": "1.0.0",
    }


@app.post("/generate-logs")
async def generate_logs(count: int = 10) -> dict[str, str]:
    """Generate a specified number of sample logs."""

    if count > 100:
        logger.warning(
            "Large log generation request",
            extra={
                "requested_count": count,
                "max_allowed": 100,
                "action": "capping_request",
            },
        )
        count = 100

    logger.info(
        "Starting log generation",
        extra={"log_count": count, "endpoint": GENERATE_LOGS_PATH},
    )

    log_types = [
        "user_action",
        "system_event",
        "api_call",
        "database_query",
        "file_operation",
    ]
    log_levels = [logging.INFO, logging.WARNING, logging.ERROR, logging.DEBUG]

    for i in range(count):
        log_type = random.choice(log_types)
        level = random.choice(log_levels)

        # Generate contextual log data based on type
        extra_data = generate_log_context(log_type, i)

        logger.log(
            level,
            f"Sample {log_type} log entry {i+1}",
            extra=extra_data,
        )

        # Small delay to make logs more realistic
        await asyncio.sleep(0.1)

    logger.info(
        "Log generation completed",
        extra={"generated_count": count, "endpoint": GENERATE_LOGS_PATH},
    )

    return {
        "message": f"Generated {count} log entries",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/simulate-error")
async def simulate_error() -> dict[str, Any]:
    """Simulate an application error for testing error logging."""

    error_types = [
        {
            "type": "validation",
            "message": "Invalid user input detected",
        },
        {
            "type": "database",
            "message": "Database connection timeout",
        },
        {
            "type": "external_api",
            "message": "Third-party API returned 503",
        },
        {
            "type": "permission",
            "message": "Insufficient permissions for operation",
        },
        {
            "type": "resource",
            "message": "Resource not found",
        },
    ]

    error = random.choice(error_types)

    logger.error(
        f"Simulated error: {error['message']}",
        extra={
            "error_type": error["type"],
            "error_code": f"E{random.randint(1000, 9999)}",
            "endpoint": "/simulate-error",
            "simulation": True,
            "traceback": "simulated_stack_trace_here",
        },
    )

    # Return HTTP error to client
    raise HTTPException(
        status_code=500,
        detail=f"Simulated {error['type']} error: {error['message']}",
    )


@app.get("/metrics")
async def get_metrics() -> dict[str, Any]:
    """Return application metrics."""

    metrics = {
        "requests_total": random.randint(1000, 5000),
        "response_time_avg": round(random.uniform(0.1, 2.0), 3),
        "memory_usage_mb": random.randint(128, 512),
        "cpu_usage_percent": round(random.uniform(10, 80), 2),
        "active_connections": random.randint(5, 50),
        "errors_last_hour": random.randint(0, 10),
    }

    logger.info(
        "Metrics collected",
        extra={"endpoint": "/metrics", "metrics": metrics},
    )

    return {
        "metrics": metrics,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "collection_interval": "1m",
    }


def generate_log_context(log_type: str, index: int) -> dict[str, Any]:
    """Generate contextual data for different log types."""

    base_context = {
        "log_type": log_type,
        "sequence": index,
        "service": "demo-app",
        "environment": "development",
    }

    if log_type == "user_action":
        base_context.update(
            {
                "user_id": f"user_{random.randint(1, 100)}",
                "action": random.choice(
                    [
                        "login",
                        "logout",
                        "view_page",
                        "update_profile",
                        "delete_item",
                    ]
                ),
                "ip_address": f"192.168.1.{random.randint(1, 255)}",
                "session_id": f"sess_{random.randint(10000, 99999)}",
            }
        )

    elif log_type == "system_event":
        base_context.update(
            {
                "event_type": random.choice(
                    [
                        "startup",
                        "shutdown",
                        "config_reload",
                        "backup",
                        "maintenance",
                    ]
                ),
                "system_component": random.choice(
                    [
                        "web_server",
                        "database",
                        "cache",
                        "scheduler",
                    ]
                ),
                "resource_usage": {
                    "cpu": f"{random.randint(10, 90)}%",
                    "memory": f"{random.randint(128, 1024)}MB",
                },
            }
        )

    elif log_type == "api_call":
        choices = ["users", "orders", "products", "reports"]
        base_context.update(
            {
                "method": random.choice(["GET", "POST", "PUT", "DELETE"]),
                "endpoint": f"/api/v1/{random.choice(choices)}",
                "status_code": random.choice([200, 201, 400, 404, 500]),
                "response_time_ms": random.randint(50, 2000),
                "request_id": f"req_{random.randint(100000, 999999)}",
            }
        )

    elif log_type == "database_query":
        base_context.update(
            {
                "query_type": random.choice(
                    [
                        "SELECT",
                        "INSERT",
                        "UPDATE",
                        "DELETE",
                    ]
                ),
                "table": random.choice(
                    [
                        "users",
                        "orders",
                        "products",
                        "logs",
                    ]
                ),
                "execution_time_ms": random.randint(10, 500),
                "rows_affected": random.randint(0, 100),
                "query_id": f"q_{random.randint(1000, 9999)}",
            }
        )

    elif log_type == "file_operation":
        actions = ["read", "write", "delete", "move", "copy"]
        base_context.update(
            {
                "operation": random.choice(actions),
                "file_path": f"/app/data/file_{random.randint(1, 100)}.txt",
                "file_size_bytes": random.randint(1024, 1048576),
                "duration_ms": random.randint(5, 100),
            }
        )

    return base_context


async def generate_background_logs() -> None:
    """
    Generate background logs periodically to
    simulate real application activity.
    """

    logger.info("Starting background log generation task")

    while True:
        try:
            # Generate logs every 30-60 seconds
            await asyncio.sleep(random.randint(30, 60))

            # Generate 1-5 background logs
            log_count = random.randint(1, 5)

            for _ in range(log_count):
                log_type = random.choice(
                    ["system_event", "background_task", "health_check"]
                )

                if log_type == "background_task":
                    logger.info(
                        "Background task executed",
                        extra={
                            "task_name": random.choice(
                                [
                                    "data_cleanup",
                                    "report_generation",
                                    "cache_refresh",
                                ]
                            ),
                            "duration_seconds": random.randint(5, 120),
                            "status": "completed",
                        },
                    )
                elif log_type == "health_check":
                    logger.info(
                        "Automated health check",
                        extra={
                            "check_type": "internal",
                            "all_systems": "operational",
                            "last_error": None,
                        },
                    )
                else:
                    logger.info(
                        "System monitoring update",
                        extra={
                            "cpu_usage": f"{random.randint(10, 80)}%",
                            "memory_usage": f"{random.randint(200, 800)}MB",
                            "disk_usage": f"{random.randint(30, 70)}%",
                        },
                    )

        except Exception as e:
            logger.error(
                "Error in background log generation",
                extra={"error": str(e), "task": "background_logs"},
            )


if __name__ == "__main__":
    # Log application startup
    logger.info(
        "Starting FastAPI application",
        extra={"service": "demo-app", "port": 8000, "log_level": "INFO"},
    )

    # Run the application
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
