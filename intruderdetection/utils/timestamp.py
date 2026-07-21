from datetime import datetime

def get_timestamp():
    """
    Returns the current timestamp in 'YYYY-MM-DD HH:MM:SS' format.
    """
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
