"""
Flight data parsing and processing module for AutoBrowse AI.
Handles extraction and normalization of flight information from web pages.
"""

import re
from typing import Dict, List, Optional, Any
from datetime import datetime, date
from dataclasses import dataclass

from ..utils.logger import logger


@dataclass
class FlightInfo:
    """Data class for flight information."""
    airline: str
    flight_number: Optional[str] = None
    departure_time: Optional[str] = None
    arrival_time: Optional[str] = None
    price: Optional[float] = None
    currency: str = "USD"
    stops: int = 0
    duration: Optional[str] = None
    departure_airport: Optional[str] = None
    arrival_airport: Optional[str] = None
    source: Optional[str] = None
    url: Optional[str] = None


class FlightParser:
    """Parser for extracting flight information from web pages."""
    
    def __init__(self):
        """Initialize the flight parser."""
        self.price_patterns = [
            r'\$(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'(\d+(?:,\d{3})*(?:\.\d{2})?)\s*(?:USD|dollars?)',
            r'price[:\s]*\$?(\d+(?:,\d{3})*(?:\.\d{2})?)',
        ]
        
        self.time_patterns = [
            r'(\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?)',
            r'(\d{1,2}:\d{2})',
        ]
        
        self.airline_patterns = [
            r'(American Airlines|Delta|United|Southwest|JetBlue|Spirit|Frontier|Alaska)',
            r'(AA|DL|UA|WN|B6|NK|F9|AS)\s*(\d+)',
        ]
        
        self.duration_patterns = [
            r'(\d+h\s*\d*m)',
            r'(\d+)\s*hours?\s*(\d+)\s*minutes?',
            r'duration[:\s]*(\d+:\d+)',
        ]
    
    def extract_price(self, text: str) -> Optional[float]:
        """
        Extract price from text.
        
        Args:
            text: Text containing price information
        
        Returns:
            Extracted price as float or None
        """
        for pattern in self.price_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    price_str = match.group(1).replace(',', '')
                    return float(price_str)
                except (ValueError, AttributeError):
                    continue
        
        return None
    
    def extract_times(self, text: str) -> tuple[Optional[str], Optional[str]]:
        """
        Extract departure and arrival times from text.
        
        Args:
            text: Text containing time information
        
        Returns:
            Tuple of (departure_time, arrival_time)
        """
        times = []
        
        for pattern in self.time_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            times.extend(matches)
        
        if len(times) >= 2:
            return times[0], times[1]
        elif len(times) == 1:
            return times[0], None
        else:
            return None, None
    
    def extract_airline(self, text: str) -> Optional[str]:
        """
        Extract airline information from text.
        
        Args:
            text: Text containing airline information
        
        Returns:
            Extracted airline name or None
        """
        for pattern in self.airline_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def extract_duration(self, text: str) -> Optional[str]:
        """
        Extract flight duration from text.
        
        Args:
            text: Text containing duration information
        
        Returns:
            Extracted duration string or None
        """
        for pattern in self.duration_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if len(match.groups()) == 2:
                    hours, minutes = match.groups()
                    return f"{hours}h {minutes}m"
                else:
                    return match.group(1)
        
        return None
    
    def extract_stops(self, text: str) -> int:
        """
        Extract number of stops from text.
        
        Args:
            text: Text containing stop information
        
        Returns:
            Number of stops (0 for direct flights)
        """
        text_lower = text.lower()
        
        if 'direct' in text_lower or 'nonstop' in text_lower:
            return 0
        elif '1 stop' in text_lower or 'one stop' in text_lower:
            return 1
        elif '2 stops' in text_lower or 'two stops' in text_lower:
            return 2
        elif '3 stops' in text_lower or 'three stops' in text_lower:
            return 3
        
        # Look for patterns like "1 stop", "2 stops", etc.
        stop_match = re.search(r'(\d+)\s*stop', text_lower)
        if stop_match:
            return int(stop_match.group(1))
        
        return 0
    
    def parse_flight_data(self, text: str, source: str = None) -> List[FlightInfo]:
        """
        Parse flight data from text.
        
        Args:
            text: Text containing flight information
            source: Source of the flight data
        
        Returns:
            List of FlightInfo objects
        """
        flights = []
        
        # Split text into potential flight entries
        # This is a simplified approach - in practice, you'd need more sophisticated parsing
        lines = text.split('\n')
        current_flight = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Try to extract flight information from this line
            price = self.extract_price(line)
            if price:
                current_flight['price'] = price
            
            airline = self.extract_airline(line)
            if airline:
                current_flight['airline'] = airline
            
            departure_time, arrival_time = self.extract_times(line)
            if departure_time:
                current_flight['departure_time'] = departure_time
            if arrival_time:
                current_flight['arrival_time'] = arrival_time
            
            duration = self.extract_duration(line)
            if duration:
                current_flight['duration'] = duration
            
            stops = self.extract_stops(line)
            if stops is not None:
                current_flight['stops'] = stops
            
            # If we have enough information, create a flight object
            if len(current_flight) >= 2:  # At least airline and one other field
                flight = FlightInfo(
                    airline=current_flight.get('airline', 'Unknown'),
                    price=current_flight.get('price'),
                    departure_time=current_flight.get('departure_time'),
                    arrival_time=current_flight.get('arrival_time'),
                    duration=current_flight.get('duration'),
                    stops=current_flight.get('stops', 0),
                    source=source
                )
                flights.append(flight)
                current_flight = {}
        
        logger.info(f"📊 Parsed {len(flights)} flights from {source}")
        return flights
    
    def normalize_flight_data(self, flights: List[FlightInfo]) -> List[FlightInfo]:
        """
        Normalize and clean flight data.
        
        Args:
            flights: List of FlightInfo objects
        
        Returns:
            Normalized list of FlightInfo objects
        """
        normalized_flights = []
        
        for flight in flights:
            # Normalize airline names
            if flight.airline:
                flight.airline = self.normalize_airline_name(flight.airline)
            
            # Normalize times
            if flight.departure_time:
                flight.departure_time = self.normalize_time(flight.departure_time)
            if flight.arrival_time:
                flight.arrival_time = self.normalize_time(flight.arrival_time)
            
            # Ensure price is positive
            if flight.price and flight.price < 0:
                flight.price = abs(flight.price)
            
            normalized_flights.append(flight)
        
        return normalized_flights
    
    def normalize_airline_name(self, airline: str) -> str:
        """
        Normalize airline name to standard format.
        
        Args:
            airline: Raw airline name
        
        Returns:
            Normalized airline name
        """
        airline = airline.strip().upper()
        
        # Common airline abbreviations
        airline_map = {
            'AA': 'American Airlines',
            'DL': 'Delta Air Lines',
            'UA': 'United Airlines',
            'WN': 'Southwest Airlines',
            'B6': 'JetBlue Airways',
            'NK': 'Spirit Airlines',
            'F9': 'Frontier Airlines',
            'AS': 'Alaska Airlines',
        }
        
        return airline_map.get(airline, airline)
    
    def normalize_time(self, time_str: str) -> str:
        """
        Normalize time format.
        
        Args:
            time_str: Time string in various formats
        
        Returns:
            Normalized time string
        """
        # Remove extra spaces and normalize format
        time_str = time_str.strip()
        
        # Convert 12-hour to 24-hour format if needed
        if 'PM' in time_str.upper() or 'AM' in time_str.upper():
            try:
                # This is a simplified conversion - in practice, you'd use datetime
                return time_str
            except:
                return time_str
        
        return time_str
    
    def filter_flights_by_criteria(self, 
                                 flights: List[FlightInfo],
                                 max_price: Optional[float] = None,
                                 preferred_airlines: Optional[List[str]] = None,
                                 max_stops: Optional[int] = None) -> List[FlightInfo]:
        """
        Filter flights based on criteria.
        
        Args:
            flights: List of flights to filter
            max_price: Maximum price filter
            preferred_airlines: List of preferred airlines
            max_stops: Maximum number of stops
        
        Returns:
            Filtered list of flights
        """
        filtered_flights = flights
        
        if max_price is not None:
            filtered_flights = [f for f in filtered_flights if f.price and f.price <= max_price]
        
        if preferred_airlines:
            preferred_airlines = [airline.upper() for airline in preferred_airlines]
            filtered_flights = [f for f in filtered_flights if f.airline.upper() in preferred_airlines]
        
        if max_stops is not None:
            filtered_flights = [f for f in filtered_flights if f.stops <= max_stops]
        
        logger.info(f"🔍 Filtered {len(flights)} flights to {len(filtered_flights)} based on criteria")
        return filtered_flights
