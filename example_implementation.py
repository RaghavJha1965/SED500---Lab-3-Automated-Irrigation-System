"""
Automated Irrigation System - Example Implementation
This file demonstrates the implementation of key classes from the system design.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from typing import List, Optional, Dict, Tuple
from uuid import UUID, uuid4
import numpy as np


# ===========================
# ENUMERATIONS
# ===========================

class PlantType(Enum):
    FLOWER = "flower"
    TREE = "tree"
    SHRUB = "shrub"
    GRASS = "grass"


class GrowthStage(Enum):
    SEEDLING = "seedling"
    VEGETATIVE = "vegetative"
    FLOWERING = "flowering"
    FRUITING = "fruiting"
    MATURE = "mature"


class HealthStatus(Enum):
    HEALTHY = "healthy"
    STRESSED = "stressed"
    UNHEALTHY = "unhealthy"
    DEAD = "dead"


class DeviceStatus(Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"
    MAINTENANCE = "maintenance"


class EventStatus(Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Priority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class ZoneType(Enum):
    GARDEN = "garden"
    ORCHARD = "orchard"
    LAWN = "lawn"
    MIXED = "mixed"


# ===========================
# VALUE OBJECTS
# ===========================

@dataclass
class GeoCoordinate:
    latitude: float
    longitude: float
    
    def distance_to(self, other: 'GeoCoordinate') -> float:
        """Calculate distance in meters using Haversine formula"""
        from math import radians, cos, sin, asin, sqrt
        
        lon1, lat1, lon2, lat2 = map(radians, [
            self.longitude, self.latitude, 
            other.longitude, other.latitude
        ])
        
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        r = 6371000  # Radius of earth in meters
        return c * r


@dataclass
class MoistureRequirement:
    optimal_min: float
    optimal_max: float
    critical_min: float
    critical_max: float
    
    def is_adequate(self, moisture: float) -> bool:
        return self.optimal_min <= moisture <= self.optimal_max
    
    def is_critical(self, moisture: float) -> bool:
        return moisture < self.critical_min or moisture > self.critical_max
    
    def get_deficit(self, current_moisture: float) -> float:
        if current_moisture < self.optimal_min:
            return self.optimal_min - current_moisture
        elif current_moisture > self.optimal_max:
            return 0  # Too much water, no deficit
        else:
            return 0  # Within optimal range


@dataclass
class EnvironmentConditions:
    moisture: float
    temperature: float
    humidity: float
    light: float
    timestamp: datetime


@dataclass
class SensorReading:
    reading_id: UUID
    sensor_id: UUID
    timestamp: datetime
    moisture: Optional[float] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    light: Optional[float] = None
    battery_voltage: float = 3.7
    rssi: int = -70
    
    def validate(self) -> Tuple[bool, str]:
        """Validate sensor reading values"""
        if self.moisture is not None:
            if not (0 <= self.moisture <= 100):
                return False, f"Moisture out of range: {self.moisture}"
        
        if self.temperature is not None:
            if not (-10 <= self.temperature <= 65):
                return False, f"Temperature out of range: {self.temperature}"
        
        if self.humidity is not None:
            if not (0 <= self.humidity <= 100):
                return False, f"Humidity out of range: {self.humidity}"
        
        if self.light is not None:
            if self.light < 0:
                return False, f"Light value negative: {self.light}"
        
        return True, "Valid"
    
    def is_anomaly(self, recent_readings: List['SensorReading']) -> bool:
        """Simple anomaly detection based on statistical deviation"""
        if not recent_readings or len(recent_readings) < 5:
            return False
        
        if self.moisture is not None:
            moisture_values = [r.moisture for r in recent_readings if r.moisture is not None]
            if moisture_values:
                mean = np.mean(moisture_values)
                std = np.std(moisture_values)
                if abs(self.moisture - mean) > 3 * std:  # 3-sigma rule
                    return True
        
        return False


# ===========================
# DOMAIN ENTITIES
# ===========================

class PlantSpecies:
    """Represents a plant or tree species with its requirements"""
    
    def __init__(
        self,
        species_id: UUID,
        name: str,
        scientific_name: str,
        plant_type: PlantType,
        moisture_range: Tuple[float, float],
        temperature_range: Tuple[float, float],
        light_requirements: float
    ):
        self.species_id = species_id
        self.name = name
        self.scientific_name = scientific_name
        self.plant_type = plant_type
        self.moisture_range = moisture_range
        self.temperature_range = temperature_range
        self.light_requirements = light_requirements
    
    def get_moisture_requirement(self, growth_stage: GrowthStage) -> MoistureRequirement:
        """Get moisture requirements adjusted for growth stage"""
        base_min, base_max = self.moisture_range
        
        # Adjust based on growth stage
        stage_multipliers = {
            GrowthStage.SEEDLING: 1.2,      # Need more moisture
            GrowthStage.VEGETATIVE: 1.1,
            GrowthStage.FLOWERING: 1.15,
            GrowthStage.FRUITING: 1.2,
            GrowthStage.MATURE: 1.0
        }
        
        multiplier = stage_multipliers.get(growth_stage, 1.0)
        
        return MoistureRequirement(
            optimal_min=base_min * multiplier,
            optimal_max=base_max * multiplier,
            critical_min=base_min * multiplier * 0.7,
            critical_max=base_max * multiplier * 1.3
        )


class Plant:
    """Represents an individual plant or tree in the system"""
    
    def __init__(
        self,
        plant_id: UUID,
        species: PlantSpecies,
        location: GeoCoordinate,
        plant_date: datetime,
        zone_id: UUID
    ):
        self.plant_id = plant_id
        self.species = species
        self.location = location
        self.plant_date = plant_date
        self.zone_id = zone_id
        self.health_status = HealthStatus.HEALTHY
        self.last_health_check = datetime.now()
    
    @property
    def age_days(self) -> int:
        """Calculate plant age in days"""
        return (datetime.now() - self.plant_date).days
    
    @property
    def growth_stage(self) -> GrowthStage:
        """Determine growth stage based on age and species"""
        age = self.age_days
        
        # Simplified logic - would be more complex in reality
        if age < 30:
            return GrowthStage.SEEDLING
        elif age < 90:
            return GrowthStage.VEGETATIVE
        elif age < 150:
            return GrowthStage.FLOWERING
        elif age < 210:
            return GrowthStage.FRUITING
        else:
            return GrowthStage.MATURE
    
    def get_moisture_requirements(
        self, 
        temperature: float, 
        humidity: float, 
        light: float
    ) -> MoistureRequirement:
        """Get moisture requirements adjusted for current conditions"""
        base_req = self.species.get_moisture_requirement(self.growth_stage)
        
        # Adjust for temperature (higher temp = more water needed)
        temp_factor = 1.0
        if temperature > 40:
            temp_factor = 1.3
        elif temperature > 35:
            temp_factor = 1.15
        elif temperature > 30:
            temp_factor = 1.05
        
        # Adjust for humidity (lower humidity = more water needed)
        humidity_factor = 1.0
        if humidity < 20:
            humidity_factor = 1.2
        elif humidity < 40:
            humidity_factor = 1.1
        
        combined_factor = temp_factor * humidity_factor
        
        return MoistureRequirement(
            optimal_min=base_req.optimal_min * combined_factor,
            optimal_max=base_req.optimal_max * combined_factor,
            critical_min=base_req.critical_min * combined_factor,
            critical_max=base_req.critical_max * combined_factor
        )
    
    def calculate_water_needs(self, conditions: EnvironmentConditions) -> float:
        """Calculate water needs in liters"""
        requirements = self.get_moisture_requirements(
            conditions.temperature,
            conditions.humidity,
            conditions.light
        )
        
        deficit = requirements.get_deficit(conditions.moisture)
        
        # Estimate water volume needed
        # Assuming 1% moisture increase requires 1 liter per m² of coverage
        # Average plant covers about 1 m²
        water_liters = deficit * 1.0
        
        return max(0, water_liters)


class Sensor:
    """IoT sensor node"""
    
    def __init__(
        self,
        sensor_id: UUID,
        device_eui: str,
        location: GeoCoordinate,
        zone_id: UUID
    ):
        self.sensor_id = sensor_id
        self.device_eui = device_eui
        self.location = location
        self.zone_id = zone_id
        self.installation_date = datetime.now()
        self.last_calibration = datetime.now()
        self.calibration_interval_days = 90
        self.battery_level = 100.0
        self.signal_strength = -70
        self.status = DeviceStatus.ONLINE
        self.firmware_version = "1.0.0"
        self._reading_history: List[SensorReading] = []
    
    def add_reading(self, reading: SensorReading):
        """Add a new reading to history"""
        self._reading_history.append(reading)
        # Keep only last 1000 readings in memory
        if len(self._reading_history) > 1000:
            self._reading_history = self._reading_history[-1000:]
    
    def get_latest_reading(self) -> Optional[SensorReading]:
        """Get most recent reading"""
        return self._reading_history[-1] if self._reading_history else None
    
    def get_reading_history(self, hours: int = 24) -> List[SensorReading]:
        """Get readings from last N hours"""
        cutoff = datetime.now() - timedelta(hours=hours)
        return [r for r in self._reading_history if r.timestamp >= cutoff]
    
    def is_healthy(self) -> bool:
        """Check if sensor is functioning properly"""
        if self.status == DeviceStatus.OFFLINE:
            return False
        
        latest = self.get_latest_reading()
        if latest is None:
            return False
        
        # Check if reading is recent (within 1 hour)
        age = datetime.now() - latest.timestamp
        if age > timedelta(hours=1):
            return False
        
        # Check battery level
        if self.battery_level < 20:
            return False
        
        return True
    
    def needs_calibration(self) -> bool:
        """Check if sensor needs recalibration"""
        days_since_calibration = (datetime.now() - self.last_calibration).days
        return days_since_calibration >= self.calibration_interval_days
    
    def needs_maintenance(self) -> bool:
        """Check if sensor needs maintenance"""
        return (
            self.battery_level < 30 or
            self.needs_calibration() or
            self.status == DeviceStatus.DEGRADED
        )


class Sprinkler:
    """Sprinkler controller"""
    
    def __init__(
        self,
        sprinkler_id: UUID,
        device_id: str,
        location: GeoCoordinate,
        zone_id: UUID,
        max_flow_rate: float = 30.0  # L/min
    ):
        self.sprinkler_id = sprinkler_id
        self.device_id = device_id
        self.location = location
        self.zone_id = zone_id
        self.max_flow_rate = max_flow_rate
        self.coverage_radius = 15.0  # meters
        self.installation_date = datetime.now()
        self.last_maintenance = datetime.now()
        self.status = DeviceStatus.ONLINE
        self.is_active = False
        self.current_flow_rate = 0.0
        self._flow_history: List[Dict] = []
    
    def set_flow_rate(self, rate: float) -> Tuple[bool, str]:
        """Set the flow rate"""
        if rate < 0:
            return False, "Flow rate cannot be negative"
        if rate > self.max_flow_rate:
            return False, f"Flow rate exceeds maximum ({self.max_flow_rate} L/min)"
        
        self.current_flow_rate = rate
        return True, "Flow rate set successfully"
    
    def start_irrigation(self, duration: timedelta, flow_rate: float) -> Tuple[bool, str]:
        """Start irrigation"""
        if self.is_active:
            return False, "Sprinkler is already active"
        
        if self.status != DeviceStatus.ONLINE:
            return False, f"Sprinkler is {self.status.value}"
        
        success, message = self.set_flow_rate(flow_rate)
        if not success:
            return False, message
        
        self.is_active = True
        
        # Log irrigation start
        self._flow_history.append({
            'start_time': datetime.now(),
            'planned_duration': duration,
            'flow_rate': flow_rate,
            'status': 'started'
        })
        
        return True, "Irrigation started"
    
    def stop_irrigation(self) -> Tuple[bool, str]:
        """Stop irrigation"""
        if not self.is_active:
            return False, "Sprinkler is not active"
        
        self.is_active = False
        self.current_flow_rate = 0.0
        
        # Update last history entry
        if self._flow_history:
            self._flow_history[-1]['end_time'] = datetime.now()
            self._flow_history[-1]['status'] = 'completed'
        
        return True, "Irrigation stopped"
    
    def emergency_stop(self):
        """Emergency stop (always succeeds)"""
        self.is_active = False
        self.current_flow_rate = 0.0
        if self._flow_history:
            self._flow_history[-1]['end_time'] = datetime.now()
            self._flow_history[-1]['status'] = 'emergency_stopped'
    
    def detect_clog(self, expected_flow: float, actual_flow: float) -> bool:
        """Detect if sprinkler is clogged based on flow rate"""
        if expected_flow == 0:
            return False
        
        flow_ratio = actual_flow / expected_flow
        return flow_ratio < 0.7  # 30% or more reduction indicates clog
    
    def get_water_usage(self, start: datetime, end: datetime) -> float:
        """Calculate total water usage in liters for time period"""
        total = 0.0
        for record in self._flow_history:
            record_start = record.get('start_time')
            record_end = record.get('end_time')
            
            if record_start and record_end:
                if record_start >= start and record_end <= end:
                    duration_minutes = (record_end - record_start).total_seconds() / 60
                    total += record['flow_rate'] * duration_minutes
        
        return total


class IrrigationZone:
    """Geographical zone with associated sensors and sprinklers"""
    
    def __init__(
        self,
        zone_id: UUID,
        name: str,
        zone_type: ZoneType,
        area_sqm: float
    ):
        self.zone_id = zone_id
        self.name = name
        self.zone_type = zone_type
        self.area_sqm = area_sqm
        self.plants: List[Plant] = []
        self.sensors: List[Sensor] = []
        self.sprinklers: List[Sprinkler] = []
        self.active = True
        self.priority = 2
    
    def add_plant(self, plant: Plant):
        """Add a plant to the zone"""
        self.plants.append(plant)
    
    def add_sensor(self, sensor: Sensor):
        """Add a sensor to the zone"""
        self.sensors.append(sensor)
    
    def add_sprinkler(self, sprinkler: Sprinkler):
        """Add a sprinkler to the zone"""
        self.sprinklers.append(sprinkler)
    
    def get_healthy_sensors(self) -> List[Sensor]:
        """Get all healthy sensors in zone"""
        return [s for s in self.sensors if s.is_healthy()]
    
    def get_average_conditions(self) -> Optional[EnvironmentConditions]:
        """Calculate average environmental conditions from all sensors"""
        healthy_sensors = self.get_healthy_sensors()
        if not healthy_sensors:
            return None
        
        readings = [s.get_latest_reading() for s in healthy_sensors]
        readings = [r for r in readings if r is not None]
        
        if not readings:
            return None
        
        avg_moisture = np.mean([r.moisture for r in readings if r.moisture is not None])
        avg_temp = np.mean([r.temperature for r in readings if r.temperature is not None])
        avg_humidity = np.mean([r.humidity for r in readings if r.humidity is not None])
        avg_light = np.mean([r.light for r in readings if r.light is not None])
        
        return EnvironmentConditions(
            moisture=float(avg_moisture),
            temperature=float(avg_temp),
            humidity=float(avg_humidity),
            light=float(avg_light),
            timestamp=datetime.now()
        )
    
    def calculate_water_budget(self) -> float:
        """Calculate total water needs for all plants in zone"""
        conditions = self.get_average_conditions()
        if conditions is None:
            return 0.0
        
        total_water = sum(plant.calculate_water_needs(conditions) for plant in self.plants)
        return total_water
    
    def get_moisture_deficit(self) -> float:
        """Calculate average moisture deficit across all plants"""
        conditions = self.get_average_conditions()
        if conditions is None:
            return 0.0
        
        if not self.plants:
            return 0.0
        
        total_deficit = 0.0
        for plant in self.plants:
            requirements = plant.get_moisture_requirements(
                conditions.temperature,
                conditions.humidity,
                conditions.light
            )
            total_deficit += requirements.get_deficit(conditions.moisture)
        
        return total_deficit / len(self.plants)
    
    def needs_irrigation(self) -> bool:
        """Determine if zone needs irrigation"""
        deficit = self.get_moisture_deficit()
        return deficit > 5.0  # More than 5% moisture deficit


class IrrigationEvent:
    """Single irrigation action"""
    
    def __init__(
        self,
        sprinkler_id: UUID,
        zone_id: UUID,
        scheduled_start: datetime,
        planned_duration: timedelta,
        planned_flow_rate: float,
        reason: str,
        priority: Priority = Priority.MEDIUM
    ):
        self.event_id = uuid4()
        self.sprinkler_id = sprinkler_id
        self.zone_id = zone_id
        self.scheduled_start = scheduled_start
        self.actual_start: Optional[datetime] = None
        self.planned_duration = planned_duration
        self.actual_duration: Optional[timedelta] = None
        self.planned_flow_rate = planned_flow_rate
        self.actual_flow_rate: Optional[float] = None
        self.status = EventStatus.SCHEDULED
        self.reason = reason
        self.priority = priority
        self.created_at = datetime.now()
    
    def is_due(self) -> bool:
        """Check if event should be executed now"""
        return (
            self.status == EventStatus.SCHEDULED and
            datetime.now() >= self.scheduled_start
        )
    
    def can_execute(self) -> bool:
        """Check if event can be executed"""
        return self.status == EventStatus.SCHEDULED
    
    def execute(self, sprinkler: Sprinkler) -> Tuple[bool, str]:
        """Execute the irrigation event"""
        if not self.can_execute():
            return False, f"Cannot execute event in {self.status.value} state"
        
        success, message = sprinkler.start_irrigation(
            self.planned_duration,
            self.planned_flow_rate
        )
        
        if success:
            self.status = EventStatus.IN_PROGRESS
            self.actual_start = datetime.now()
            self.actual_flow_rate = self.planned_flow_rate
        else:
            self.status = EventStatus.FAILED
        
        return success, message
    
    def complete(self):
        """Mark event as completed"""
        self.status = EventStatus.COMPLETED
        if self.actual_start:
            self.actual_duration = datetime.now() - self.actual_start
    
    def cancel(self, reason: str) -> Tuple[bool, str]:
        """Cancel the event"""
        if self.status == EventStatus.COMPLETED:
            return False, "Cannot cancel completed event"
        
        self.status = EventStatus.CANCELLED
        self.reason += f" | Cancelled: {reason}"
        return True, "Event cancelled"
    
    def get_estimated_water_usage(self) -> float:
        """Get estimated water usage in liters"""
        duration_minutes = self.planned_duration.total_seconds() / 60
        return self.planned_flow_rate * duration_minutes


# ===========================
# SERVICE LAYER
# ===========================

class IrrigationDecisionEngine:
    """Core intelligence for irrigation decisions"""
    
    def __init__(self):
        self.zones: Dict[UUID, IrrigationZone] = {}
    
    def register_zone(self, zone: IrrigationZone):
        """Register a zone with the decision engine"""
        self.zones[zone.zone_id] = zone
    
    def evaluate_zone(self, zone: IrrigationZone) -> Optional[IrrigationEvent]:
        """Evaluate if a zone needs irrigation and create event if needed"""
        
        # Check if zone needs irrigation
        if not zone.needs_irrigation():
            return None
        
        conditions = zone.get_average_conditions()
        if conditions is None:
            return None
        
        # Calculate water needs
        water_volume = zone.calculate_water_budget()
        
        # Select sprinkler (simplified - just use first active one)
        active_sprinklers = [s for s in zone.sprinklers if s.status == DeviceStatus.ONLINE]
        if not active_sprinklers:
            return None
        
        sprinkler = active_sprinklers[0]
        
        # Determine flow rate (adjust for temperature)
        base_flow_rate = 20.0  # L/min
        if conditions.temperature > 40:
            flow_rate = min(sprinkler.max_flow_rate, base_flow_rate * 1.2)
        elif conditions.temperature > 35:
            flow_rate = min(sprinkler.max_flow_rate, base_flow_rate * 1.1)
        else:
            flow_rate = base_flow_rate
        
        # Calculate duration
        duration_minutes = water_volume / flow_rate
        duration = timedelta(minutes=max(10, min(60, duration_minutes)))  # 10-60 minutes
        
        # Determine schedule time (prefer early morning or evening)
        now = datetime.now()
        hour = now.hour
        
        if 12 <= hour <= 16:  # Avoid midday
            scheduled_start = now.replace(hour=18, minute=0, second=0, microsecond=0)
        elif hour >= 20 or hour < 5:  # Too late or too early
            scheduled_start = (now + timedelta(days=1)).replace(hour=6, minute=0, second=0, microsecond=0)
        else:
            scheduled_start = now + timedelta(minutes=5)  # Start soon
        
        # Determine priority
        deficit = zone.get_moisture_deficit()
        if deficit > 30:
            priority = Priority.CRITICAL
        elif deficit > 20:
            priority = Priority.HIGH
        elif deficit > 10:
            priority = Priority.MEDIUM
        else:
            priority = Priority.LOW
        
        # Create irrigation event
        event = IrrigationEvent(
            sprinkler_id=sprinkler.sprinkler_id,
            zone_id=zone.zone_id,
            scheduled_start=scheduled_start,
            planned_duration=duration,
            planned_flow_rate=flow_rate,
            reason=f"Moisture deficit: {deficit:.1f}%, Water needed: {water_volume:.1f}L",
            priority=priority
        )
        
        return event
    
    def calculate_irrigation_schedule(self) -> List[IrrigationEvent]:
        """Calculate irrigation schedule for all zones"""
        events = []
        
        for zone in self.zones.values():
            if not zone.active:
                continue
            
            event = self.evaluate_zone(zone)
            if event:
                events.append(event)
        
        # Sort by priority (highest first) then by scheduled time
        events.sort(key=lambda e: (-e.priority.value, e.scheduled_start))
        
        return events


# ===========================
# EXAMPLE USAGE
# ===========================

def main():
    """Demonstrate the irrigation system"""
    
    print("=== Automated Irrigation System - Example ===\n")
    
    # Create a plant species (Rose)
    rose_species = PlantSpecies(
        species_id=uuid4(),
        name="Rose",
        scientific_name="Rosa spp.",
        plant_type=PlantType.FLOWER,
        moisture_range=(40, 60),  # 40-60% moisture
        temperature_range=(15, 30),
        light_requirements=1000  # μmol/m²/s
    )
    
    # Create an irrigation zone
    zone = IrrigationZone(
        zone_id=uuid4(),
        name="Rose Garden Section A",
        zone_type=ZoneType.GARDEN,
        area_sqm=100.0
    )
    
    # Add plants to zone
    dubai_location = GeoCoordinate(25.2048, 55.2708)  # Dubai coordinates
    for i in range(20):
        plant = Plant(
            plant_id=uuid4(),
            species=rose_species,
            location=GeoCoordinate(
                dubai_location.latitude + 0.0001 * i,
                dubai_location.longitude + 0.0001 * i
            ),
            plant_date=datetime.now() - timedelta(days=60),  # 60 days old
            zone_id=zone.zone_id
        )
        zone.add_plant(plant)
    
    print(f"Created zone '{zone.name}' with {len(zone.plants)} plants\n")
    
    # Add sensors to zone
    for i in range(3):
        sensor = Sensor(
            sensor_id=uuid4(),
            device_eui=f"0000000000{i:06d}",
            location=GeoCoordinate(
                dubai_location.latitude + 0.0001 * i * 5,
                dubai_location.longitude + 0.0001 * i * 5
            ),
            zone_id=zone.zone_id
        )
        
        # Simulate sensor reading (low moisture - needs irrigation)
        reading = SensorReading(
            reading_id=uuid4(),
            sensor_id=sensor.sensor_id,
            timestamp=datetime.now(),
            moisture=32.0,  # Below optimal range
            temperature=38.0,  # Hot day in Dubai
            humidity=35.0,
            light=1500.0
        )
        sensor.add_reading(reading)
        zone.add_sensor(sensor)
    
    print(f"Added {len(zone.sensors)} sensors to zone\n")
    
    # Add sprinkler to zone
    sprinkler = Sprinkler(
        sprinkler_id=uuid4(),
        device_id="SPRINKLER-001",
        location=dubai_location,
        zone_id=zone.zone_id,
        max_flow_rate=30.0
    )
    zone.add_sprinkler(sprinkler)
    
    print(f"Added sprinkler to zone\n")
    
    # Get current conditions
    conditions = zone.get_average_conditions()
    if conditions:
        print("Current Conditions:")
        print(f"  Moisture: {conditions.moisture:.1f}%")
        print(f"  Temperature: {conditions.temperature:.1f}°C")
        print(f"  Humidity: {conditions.humidity:.1f}%")
        print(f"  Light: {conditions.light:.1f} μmol/m²/s")
        print()
    
    # Check if irrigation is needed
    print(f"Moisture deficit: {zone.get_moisture_deficit():.1f}%")
    print(f"Water budget: {zone.calculate_water_budget():.1f} liters")
    print(f"Needs irrigation: {zone.needs_irrigation()}\n")
    
    # Create decision engine and calculate schedule
    engine = IrrigationDecisionEngine()
    engine.register_zone(zone)
    
    schedule = engine.calculate_irrigation_schedule()
    
    if schedule:
        print(f"Generated {len(schedule)} irrigation event(s):\n")
        for event in schedule:
            print(f"Event {event.event_id}:")
            print(f"  Zone: {zone.name}")
            print(f"  Scheduled: {event.scheduled_start.strftime('%Y-%m-%d %H:%M')}")
            print(f"  Duration: {event.planned_duration}")
            print(f"  Flow Rate: {event.planned_flow_rate:.1f} L/min")
            print(f"  Estimated Water: {event.get_estimated_water_usage():.1f} liters")
            print(f"  Priority: {event.priority.name}")
            print(f"  Reason: {event.reason}")
            print()
            
            # Simulate executing the event
            if event.is_due():
                success, message = event.execute(sprinkler)
                print(f"  Execution: {message}")
                if success:
                    print(f"  Sprinkler is now active at {sprinkler.current_flow_rate} L/min")
    else:
        print("No irrigation needed at this time.\n")
    
    print("\n=== Example Complete ===")


if __name__ == "__main__":
    main()

