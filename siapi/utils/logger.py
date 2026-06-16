import logging

__LOGGER_NAME = "siapi"
__LOG_FILE = f"/tmp/{__LOGGER_NAME}.log"

def configure_logger(log_name:str, log_level:str, log_file:str):
    """
    Configures a common logger for the application.

    :param log_name: The name of the logger.
    :param log_level: The logging level (e.g., logging.INFO, logging.DEBUG).
    :param log_file: The file to log messages to.
    :return: Configured logger instance.
    """
    # Create a logger
    logger = logging.getLogger(log_name)
    logger.setLevel(log_level)

    # Check if logger already has handlers (to avoid duplicate messages)
    if not logger.handlers:
        # Create a console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)

        # Create a file handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(log_level)

        # Define a formatter
        formatter = logging.Formatter(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # Set formatter for handlers
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)

        # Add handlers to the logger
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger

# Configure the logger
logger = configure_logger(log_name=__LOGGER_NAME, log_level=logging.INFO, log_file=__LOG_FILE)