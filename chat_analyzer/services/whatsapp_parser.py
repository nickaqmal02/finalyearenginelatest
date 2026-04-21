import re
import logging # this is how professional works
from datetime import datetime

# setup logger for this module
logger = logging.getLogger(__name__)

def parse_whatsapp_file(file_content):
    """
    Parse WhatsApp exported .txt file
    """
    conversations = []

    # log start of parsing
    logger.info(f"Starting to parse whatsapp file")
    
    # Pattern for WhatsApp message format
    pattern = r'\[?(\d{1,2}/\d{1,2}/\d{4}), (\d{1,2}:\d{2}:\d{2})\]?\s*[-]?\s*([^:]+):\s*(.+)'
    
    #declaration section
    line_count = 0
    valid_count = 0
    error_count = 0

    for line in file_content.split('\n'):
        line_count += 1
        line = line.strip()
        if not line:
            continue
        
        match = re.match(pattern, line)
        if match:
            date_str, time_str, sender, message = match.groups()
            
            try:
                # Convert string to date and time objects
                date_obj = datetime.strptime(date_str, '%d/%m/%Y').date()
                time_obj = datetime.strptime(time_str, '%H:%M:%S').time()
                
                # Combine date and time into a single datetime object
                combined_datetime = datetime.combine(date_obj, time_obj)
                
                conversations.append({
                    'date': date_obj,
                    'time': time_obj,
                    'datetime': combined_datetime,  # ← Use combined_datetime
                    'username': sender.strip(),
                    'message': message.strip(),
                })
                valid_count += 1
            
    
            except Exception as e:
                error_count += 1
                logger.warning(f"error parsing line {line_count}: {line[:50]}... Error: {e}")
                continue
        else:
            error_count +=1 
            logger.debug(f"no match on line {line_count}: {line[:50]}...")

    #log summary 
    logger.info(f"parsing complete: {line_count}lines, {valid_count} valid, {error_count} errors")

    if valid_count == 0:
        logger.warning("no valid whatsapp messages found in file")

    return conversations