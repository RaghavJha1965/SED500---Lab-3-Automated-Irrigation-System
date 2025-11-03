# System Design and Class Diagrams
## Automated Irrigation System - Detailed Software Architecture

---

## Table of Contents
1. [System Architecture Overview](#system-architecture-overview)
2. [Class Diagrams](#class-diagrams)
3. [Sequence Diagrams](#sequence-diagrams)
4. [Component Interaction](#component-interaction)
5. [Design Patterns](#design-patterns)

---

## 1. System Architecture Overview

### 1.1 Layered Architecture

The system follows a clean architecture pattern with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                          │
│                                                                   │
│  ┌──────────────────┐    ┌──────────────────┐                  │
│  │   Web Frontend   │    │   Mobile App     │                  │
│  │   (React + TS)   │    │  (React Native)  │                  │
│  └──────────────────┘    └──────────────────┘                  │
│           │                        │                             │
│           └────────────┬───────────┘                             │
│                        │ HTTPS/WebSocket                         │
└────────────────────────┼─────────────────────────────────────────┘
                         │
┌────────────────────────┼─────────────────────────────────────────┐
│                        │      API GATEWAY LAYER                   │
│                        ▼                                          │
│           ┌─────────────────────┐                                │
│           │   FastAPI Server    │                                │
│           │  (REST + WebSocket) │                                │
│           └─────────────────────┘                                │
│                        │                                          │
└────────────────────────┼─────────────────────────────────────────┘
                         │
┌────────────────────────┼─────────────────────────────────────────┐
│              APPLICATION/BUSINESS LOGIC LAYER                     │
│                        │                                          │
│  ┌─────────────────────┴─────────────────────┐                  │
│  │                                             │                  │
│  ▼                                             ▼                  │
│  ┌──────────────────────┐      ┌──────────────────────┐         │
│  │   Sensor Service     │      │  Sprinkler Service   │         │
│  └──────────────────────┘      └──────────────────────┘         │
│  ┌──────────────────────┐      ┌──────────────────────┐         │
│  │ Decision Engine      │      │   Alert Service      │         │
│  └──────────────────────┘      └──────────────────────┘         │
│  ┌──────────────────────┐      ┌──────────────────────┐         │
│  │  Schedule Manager    │      │   ML Engine          │         │
│  └──────────────────────┘      └──────────────────────┘         │
│                        │                                          │
└────────────────────────┼─────────────────────────────────────────┘
                         │
┌────────────────────────┼─────────────────────────────────────────┐
│                 DATA ACCESS LAYER                                 │
│                        │                                          │
│  ┌─────────────────────┴─────────────────────┐                  │
│  │         Repository Pattern                 │                  │
│  ├────────────────────┬──────────────────────┤                  │
│  │  PlantRepository   │  SensorRepository    │                  │
│  │  ZoneRepository    │  SprinklerRepository │                  │
│  │  EventRepository   │  AlertRepository     │                  │
│  └────────────────────┴──────────────────────┘                  │
│                        │                                          │
└────────────────────────┼─────────────────────────────────────────┘
                         │
┌────────────────────────┼─────────────────────────────────────────┐
│                   DATABASE LAYER                                  │
│                        │                                          │
│  ┌─────────────────────┴──────────────────────────┐             │
│  │                                                  │             │
│  ▼                    ▼                  ▼                        │
│  ┌──────────────┐  ┌─────────────┐  ┌─────────┐                │
│  │ PostgreSQL   │  │  InfluxDB   │  │  Redis  │                │
│  │  (Main DB)   │  │ (Time-Series│  │ (Cache) │                │
│  └──────────────┘  └─────────────┘  └─────────┘                │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│               EXTERNAL INTEGRATION LAYER                          │
│                                                                   │
│  ┌──────────────┐  ┌───────────────┐  ┌──────────────┐         │
│  │ MQTT Broker  │  │ Weather API   │  │  Email/SMS   │         │
│  │ (Mosquitto)  │  │  Service      │  │   Gateway    │         │
│  └──────────────┘  └───────────────┘  └──────────────┘         │
│         │                   │                  │                 │
└─────────┼───────────────────┼──────────────────┼─────────────────┘
          │                   │                  │
          ▼                   ▼                  ▼
   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
   │   IoT        │   │  OpenWeather │   │   Twilio     │
   │   Devices    │   │     API      │   │   SendGrid   │
   └──────────────┘   └──────────────┘   └──────────────┘
```

### 1.2 Microservices Architecture

The application layer consists of loosely coupled services that can be deployed independently:

- **Sensor Service**: Handles all sensor-related operations
- **Sprinkler Service**: Manages sprinkler control and monitoring
- **Decision Engine**: Core irrigation intelligence
- **Schedule Manager**: Creates and manages irrigation schedules
- **ML Engine**: Machine learning model training and inference
- **Alert Service**: Notification and alerting system
- **Weather Service**: Weather data integration
- **User Service**: Authentication and user management

---

## 2. Class Diagrams

### 2.1 Domain Model Classes

#### Plant and Species Classes

```
┌─────────────────────────────────────────────────┐
│              <<Entity>>                          │
│              PlantSpecies                        │
├─────────────────────────────────────────────────┤
│ - species_id: UUID                               │
│ - name: str                                      │
│ - scientific_name: str                           │
│ - type: PlantType                                │
│ - moisture_range_min: float                      │
│ - moisture_range_max: float                      │
│ - temp_range_min: float                          │
│ - temp_range_max: float                          │
│ - light_requirements: LightLevel                 │
│ - soil_ph_min: float                             │
│ - soil_ph_max: float                             │
│ - growth_stages: List[GrowthStageInfo]           │
│ - water_efficiency_coefficient: float            │
├─────────────────────────────────────────────────┤
│ + validate_conditions(conditions): bool          │
│ + get_requirements_for_stage(stage): Requirements│
│ + get_optimal_moisture(age_days): float          │
│ + is_moisture_adequate(moisture): bool           │
└─────────────────────────────────────────────────┘
                      △
                      │ has
                      │
┌─────────────────────────────────────────────────┐
│              <<Entity>>                          │
│                 Plant                            │
├─────────────────────────────────────────────────┤
│ - plant_id: UUID                                 │
│ - species: PlantSpecies                          │
│ - location: GeoCoordinate                        │
│ - plant_date: datetime                           │
│ - zone_id: UUID                                  │
│ - health_status: HealthStatus                    │
│ - last_health_check: datetime                    │
│ - notes: str                                     │
├─────────────────────────────────────────────────┤
│ + age_days: int {computed}                       │
│ + growth_stage: GrowthStage {computed}           │
│ + get_moisture_requirements(): MoistureReq       │
│ + calculate_water_needs(conditions): float       │
│ + update_health_status(status): void             │
│ + get_optimal_irrigation_time(): TimeWindow      │
└─────────────────────────────────────────────────┘
```

#### Sensor Classes

```
┌─────────────────────────────────────────────────┐
│              <<Entity>>                          │
│                Sensor                            │
├─────────────────────────────────────────────────┤
│ - sensor_id: UUID                                │
│ - device_eui: str                                │
│ - location: GeoCoordinate                        │
│ - zone_id: UUID                                  │
│ - sensor_types: List[SensorType]                 │
│ - installation_date: datetime                    │
│ - last_calibration: datetime                     │
│ - calibration_interval_days: int                 │
│ - battery_level: float                           │
│ - signal_strength: int                           │
│ - status: DeviceStatus                           │
│ - firmware_version: str                          │
├─────────────────────────────────────────────────┤
│ + get_latest_reading(): SensorReading            │
│ + get_reading_history(hours): List[SensorReading]│
│ + is_healthy(): bool                             │
│ + needs_maintenance(): bool                      │
│ + needs_calibration(): bool                      │
│ + get_nearby_plants(radius): List[Plant]         │
│ + update_battery_level(level): void              │
│ + trigger_reading(): void                        │
└─────────────────────────────────────────────────┘
                      │
                      │ produces
                      ▼
┌─────────────────────────────────────────────────┐
│            <<ValueObject>>                       │
│            SensorReading                         │
├─────────────────────────────────────────────────┤
│ - reading_id: UUID                               │
│ - sensor_id: UUID                                │
│ - timestamp: datetime                            │
│ - moisture: Optional[float]                      │
│ - temperature: Optional[float]                   │
│ - humidity: Optional[float]                      │
│ - light: Optional[float]                         │
│ - battery_voltage: float                         │
│ - rssi: int                                      │
├─────────────────────────────────────────────────┤
│ + validate(): ValidationResult                   │
│ + is_anomaly(context): bool                      │
│ + is_within_normal_range(): bool                 │
│ + compare_with_nearby(readings): float           │
│ + to_dict(): dict                                │
└─────────────────────────────────────────────────┘
```

#### Sprinkler Classes

```
┌─────────────────────────────────────────────────┐
│              <<Entity>>                          │
│              Sprinkler                           │
├─────────────────────────────────────────────────┤
│ - sprinkler_id: UUID                             │
│ - device_id: str                                 │
│ - location: GeoCoordinate                        │
│ - zone_id: UUID                                  │
│ - sprinkler_type: SprinklerType                  │
│ - max_flow_rate: float                           │
│ - coverage_radius: float                         │
│ - installation_date: datetime                    │
│ - last_maintenance: datetime                     │
│ - status: DeviceStatus                           │
│ - is_active: bool                                │
│ - current_flow_rate: float                       │
├─────────────────────────────────────────────────┤
│ + set_flow_rate(rate): Result                    │
│ + start_irrigation(duration, rate): Result       │
│ + stop_irrigation(): Result                      │
│ + emergency_stop(): void                         │
│ + get_flow_history(hours): List[FlowRecord]      │
│ + detect_clog(): ClogStatus                      │
│ + get_actual_flow_rate(): float                  │
│ + needs_maintenance(): bool                      │
│ + get_water_usage(start, end): float             │
│ + validate_flow_rate(rate): bool                 │
└─────────────────────────────────────────────────┘
                      │
                      │ executes
                      ▼
┌─────────────────────────────────────────────────┐
│           <<ValueObject>>                        │
│          IrrigationEvent                         │
├─────────────────────────────────────────────────┤
│ - event_id: UUID                                 │
│ - sprinkler_id: UUID                             │
│ - zone_id: UUID                                  │
│ - scheduled_start: datetime                      │
│ - actual_start: Optional[datetime]               │
│ - planned_duration: timedelta                    │
│ - actual_duration: Optional[timedelta]           │
│ - planned_flow_rate: float                       │
│ - actual_flow_rate: Optional[float]              │
│ - status: EventStatus                            │
│ - reason: str                                    │
│ - priority: Priority                             │
│ - created_by: str                                │
│ - created_at: datetime                           │
├─────────────────────────────────────────────────┤
│ + execute(): Result                              │
│ + cancel(reason): Result                         │
│ + complete(): void                               │
│ + get_estimated_water_usage(): float             │
│ + get_actual_water_usage(): float                │
│ + is_due(): bool                                 │
│ + can_execute(): bool                            │
└─────────────────────────────────────────────────┘
```

#### Zone Classes

```
┌─────────────────────────────────────────────────┐
│           <<Aggregate Root>>                     │
│           IrrigationZone                         │
├─────────────────────────────────────────────────┤
│ - zone_id: UUID                                  │
│ - name: str                                      │
│ - description: str                               │
│ - zone_type: ZoneType                            │
│ - area_sqm: float                                │
│ - soil_type: SoilType                            │
│ - slope: float                                   │
│ - sun_exposure: SunExposure                      │
│ - plants: List[Plant]                            │
│ - sensors: List[Sensor]                          │
│ - sprinklers: List[Sprinkler]                    │
│ - active: bool                                   │
│ - priority: int                                  │
├─────────────────────────────────────────────────┤
│ + get_average_conditions(): EnvironmentConditions│
│ + calculate_water_budget(): float                │
│ + get_irrigation_priority(): int                 │
│ + get_healthy_sensors(): List[Sensor]            │
│ + get_active_sprinklers(): List[Sprinkler]       │
│ + get_moisture_deficit(): float                  │
│ + needs_irrigation(): bool                       │
│ + add_plant(plant): void                         │
│ + add_sensor(sensor): void                       │
│ + add_sprinkler(sprinkler): void                 │
│ + get_coverage_map(): CoverageMap                │
└─────────────────────────────────────────────────┘
```

### 2.2 Service Layer Classes

#### Sensor Service

```
┌─────────────────────────────────────────────────┐
│          <<Service>>                             │
│          SensorService                           │
├─────────────────────────────────────────────────┤
│ - sensor_repository: SensorRepository            │
│ - reading_repository: ReadingRepository          │
│ - message_queue: MessageQueue                    │
│ - anomaly_detector: AnomalyDetector              │
│ - cache: Cache                                   │
├─────────────────────────────────────────────────┤
│ + register_sensor(sensor): Result                │
│ + unregister_sensor(sensor_id): Result           │
│ + process_sensor_reading(reading): void          │
│ + get_latest_reading(sensor_id): SensorReading   │
│ + get_reading_history(sensor_id, hours): List    │
│ + detect_anomalies(sensor_id): List[Anomaly]     │
│ + get_sensor_health(): Dict[UUID, HealthStatus]  │
│ + trigger_calibration(sensor_id): void           │
│ + update_sensor_status(sensor_id, status): void  │
│ + get_sensors_by_zone(zone_id): List[Sensor]     │
│ + get_sensors_needing_maintenance(): List[Sensor]│
└─────────────────────────────────────────────────┘
```

#### Irrigation Decision Engine

```
┌─────────────────────────────────────────────────┐
│          <<Service>>                             │
│      IrrigationDecisionEngine                    │
├─────────────────────────────────────────────────┤
│ - plant_repository: PlantRepository              │
│ - zone_repository: ZoneRepository                │
│ - sensor_service: SensorService                  │
│ - weather_service: WeatherService                │
│ - ml_predictor: MLPredictor                      │
│ - config: SystemConfig                           │
├─────────────────────────────────────────────────┤
│ + calculate_irrigation_schedule(): Schedule      │
│ + evaluate_zone(zone): IrrigationDecision        │
│ + adjust_for_weather(schedule): Schedule         │
│ + optimize_water_usage(zones): Schedule          │
│ + get_next_irrigation_time(zone): datetime       │
│ + calculate_water_needs(zone): float             │
│ + should_irrigate_now(zone): bool                │
│ + get_optimal_flow_rate(zone, deficit): float    │
│ + calculate_duration(volume, flow_rate): float   │
│ + validate_schedule(schedule): ValidationResult  │
└─────────────────────────────────────────────────┘
```

#### Sprinkler Control Service

```
┌─────────────────────────────────────────────────┐
│          <<Service>>                             │
│      SprinklerControlService                     │
├─────────────────────────────────────────────────┤
│ - sprinkler_repository: SprinklerRepository      │
│ - event_repository: EventRepository              │
│ - mqtt_client: MQTTClient                        │
│ - monitor: FlowMonitor                           │
│ - logger: EventLogger                            │
├─────────────────────────────────────────────────┤
│ + execute_event(event): Result                   │
│ + start_sprinkler(sprinkler_id, flow): Result    │
│ + stop_sprinkler(sprinkler_id): Result           │
│ + emergency_stop_zone(zone_id): void             │
│ + emergency_stop_all(): void                     │
│ + monitor_flow_rate(sprinkler_id): float         │
│ + detect_malfunctions(): List[Malfunction]       │
│ + get_active_events(): List[IrrigationEvent]     │
│ + cancel_event(event_id, reason): Result         │
│ + get_sprinkler_status(sprinkler_id): Status     │
│ + update_flow_rate(sprinkler_id, rate): Result   │
└─────────────────────────────────────────────────┘
```

#### Schedule Manager

```
┌─────────────────────────────────────────────────┐
│          <<Service>>                             │
│         ScheduleManager                          │
├─────────────────────────────────────────────────┤
│ - schedule_repository: ScheduleRepository        │
│ - decision_engine: IrrigationDecisionEngine      │
│ - sprinkler_service: SprinklerControlService     │
│ - event_scheduler: EventScheduler                │
│ - conflict_resolver: ConflictResolver            │
├─────────────────────────────────────────────────┤
│ + create_schedule(zones, timeframe): Schedule    │
│ + update_schedule(schedule_id): Schedule         │
│ + get_current_schedule(): Schedule               │
│ + get_upcoming_events(hours): List[Event]        │
│ + execute_due_events(): List[Result]             │
│ + add_manual_event(event): Result                │
│ + cancel_scheduled_event(event_id): Result       │
│ + resolve_conflicts(events): List[Event]         │
│ + optimize_schedule(schedule): Schedule          │
│ + validate_schedule(schedule): ValidationResult  │
└─────────────────────────────────────────────────┘
```

#### Weather Service

```
┌─────────────────────────────────────────────────┐
│          <<Service>>                             │
│         WeatherService                           │
├─────────────────────────────────────────────────┤
│ - api_client: WeatherAPIClient                   │
│ - forecast_cache: Cache                          │
│ - location: GeoCoordinate                        │
│ - update_interval: timedelta                     │
├─────────────────────────────────────────────────┤
│ + get_current_weather(): WeatherConditions       │
│ + get_forecast(hours): List[WeatherForecast]     │
│ + get_precipitation_probability(hours): float    │
│ + get_evapotranspiration_rate(): float           │
│ + should_skip_irrigation(): bool                 │
│ + get_next_rain_time(): Optional[datetime]       │
│ + get_temperature_forecast(hours): List[float]   │
│ + update_cache(): void                           │
└─────────────────────────────────────────────────┘
```

#### Alert Service

```
┌─────────────────────────────────────────────────┐
│          <<Service>>                             │
│          AlertService                            │
├─────────────────────────────────────────────────┤
│ - alert_repository: AlertRepository              │
│ - notification_channels: List[NotificationChannel]│
│ - alert_rules: List[AlertRule]                   │
│ - escalation_manager: EscalationManager          │
├─────────────────────────────────────────────────┤
│ + send_alert(alert): Result                      │
│ + create_alert(type, severity, message): Alert   │
│ + register_alert_rule(rule): void                │
│ + get_active_alerts(): List[Alert]               │
│ + acknowledge_alert(alert_id, user): void        │
│ + resolve_alert(alert_id, resolution): void      │
│ + escalate_alert(alert_id): void                 │
│ + get_alert_history(filters): List[Alert]        │
│ + test_notification_channel(channel): Result     │
└─────────────────────────────────────────────────┘
```

### 2.3 Machine Learning Classes

```
┌─────────────────────────────────────────────────┐
│          <<Service>>                             │
│            MLEngine                              │
├─────────────────────────────────────────────────┤
│ - moisture_predictor: MoisturePredictionModel    │
│ - rl_agent: IrrigationRLAgent                    │
│ - anomaly_detector: AnomalyDetector              │
│ - health_predictor: PlantHealthPredictor         │
│ - model_registry: ModelRegistry                  │
│ - training_pipeline: TrainingPipeline            │
├─────────────────────────────────────────────────┤
│ + predict_moisture(zone, hours): float           │
│ + get_optimal_action(state): Action              │
│ + detect_anomaly(reading): bool                  │
│ + predict_plant_health(plant): HealthStatus      │
│ + train_models(data): void                       │
│ + evaluate_models(): Dict[str, float]            │
│ + deploy_model(model_name, version): void        │
│ + rollback_model(model_name): void               │
└─────────────────────────────────────────────────┘
                      │
                      │ uses
                      ▼
┌─────────────────────────────────────────────────┐
│          <<Component>>                           │
│      MoisturePredictionModel                     │
├─────────────────────────────────────────────────┤
│ - model: Sequential                              │
│ - sequence_length: int                           │
│ - scaler: StandardScaler                         │
│ - feature_names: List[str]                       │
├─────────────────────────────────────────────────┤
│ + train(historical_data): TrainingResult         │
│ + predict(conditions, forecast, hours): float    │
│ + evaluate(test_data): float                     │
│ + save_model(path): void                         │
│ + load_model(path): void                         │
│ + get_feature_importance(): Dict[str, float]     │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│          <<Component>>                           │
│        IrrigationRLAgent                         │
├─────────────────────────────────────────────────┤
│ - env: IrrigationEnvironment                     │
│ - model: DQN                                     │
│ - state_space: Space                             │
│ - action_space: Space                            │
├─────────────────────────────────────────────────┤
│ + train(timesteps): void                         │
│ + get_action(state): Action                      │
│ + evaluate(n_episodes): Tuple[float, float]      │
│ + update_policy(): void                          │
│ + save_checkpoint(path): void                    │
│ + load_checkpoint(path): void                    │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│          <<Component>>                           │
│         AnomalyDetector                          │
├─────────────────────────────────────────────────┤
│ - model: IsolationForest                         │
│ - scaler: StandardScaler                         │
│ - threshold: float                               │
│ - feature_extractor: FeatureExtractor            │
├─────────────────────────────────────────────────┤
│ + train(normal_data): void                       │
│ + detect(reading): bool                          │
│ + get_anomaly_score(reading): float              │
│ + explain_anomaly(reading): str                  │
└─────────────────────────────────────────────────┘
```

### 2.4 Repository Classes (Data Access Layer)

```
┌─────────────────────────────────────────────────┐
│        <<Interface>>                             │
│         IRepository<T>                           │
├─────────────────────────────────────────────────┤
│ + get_by_id(id): Optional[T]                     │
│ + get_all(): List[T]                             │
│ + add(entity): T                                 │
│ + update(entity): T                              │
│ + delete(id): bool                               │
│ + exists(id): bool                               │
└─────────────────────────────────────────────────┘
                      △
                      │ implements
         ┌────────────┼────────────┐
         │            │            │
┌────────────┐ ┌────────────┐ ┌──────────────┐
│   Plant    │ │   Sensor   │ │  Sprinkler   │
│ Repository │ │ Repository │ │  Repository  │
└────────────┘ └────────────┘ └──────────────┘

┌─────────────────────────────────────────────────┐
│          <<Repository>>                          │
│        SensorRepository                          │
├─────────────────────────────────────────────────┤
│ - db_session: Session                            │
├─────────────────────────────────────────────────┤
│ + get_by_id(sensor_id): Optional[Sensor]         │
│ + get_all(): List[Sensor]                        │
│ + get_by_zone(zone_id): List[Sensor]             │
│ + get_by_status(status): List[Sensor]            │
│ + get_needing_calibration(): List[Sensor]        │
│ + get_needing_maintenance(): List[Sensor]        │
│ + add(sensor): Sensor                            │
│ + update(sensor): Sensor                         │
│ + delete(sensor_id): bool                        │
│ + get_nearby(location, radius): List[Sensor]     │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│          <<Repository>>                          │
│        ReadingRepository                         │
├─────────────────────────────────────────────────┤
│ - influxdb_client: InfluxDBClient                │
├─────────────────────────────────────────────────┤
│ + add_reading(reading): void                     │
│ + get_latest(sensor_id): Optional[SensorReading] │
│ + get_history(sensor_id, start, end): List       │
│ + get_average(sensor_id, start, end): float      │
│ + get_by_zone(zone_id, start, end): List         │
│ + delete_old_readings(before_date): int          │
└─────────────────────────────────────────────────┘
```

---

## 3. Sequence Diagrams

### 3.1 Sensor Data Processing Flow

```
Actor: Sensor Node
Component: MQTT Broker
Component: Sensor Service
Component: Anomaly Detector
Component: Reading Repository
Component: Decision Engine
Component: Alert Service

Sensor Node -> MQTT Broker: Publish reading\n(topic: irrigation/sensor/{id}/data)
MQTT Broker -> Sensor Service: Deliver message
Sensor Service -> Sensor Service: Parse and validate reading
Sensor Service -> Anomaly Detector: Check for anomalies
alt Is Anomaly
    Anomaly Detector -> Alert Service: Create anomaly alert
    Alert Service -> Admin: Send notification
end
Sensor Service -> Reading Repository: Store reading (InfluxDB)
Reading Repository --> Sensor Service: Confirm stored
Sensor Service -> Decision Engine: Trigger evaluation (async)
Decision Engine -> Decision Engine: Evaluate if irrigation needed
alt Irrigation Needed
    Decision Engine -> Schedule Manager: Create irrigation event
end
```

### 3.2 Irrigation Decision and Execution Flow

```
Component: Schedule Manager
Component: Decision Engine
Component: Weather Service
Component: Sensor Service
Component: Zone Repository
Component: Sprinkler Service
Component: MQTT Broker
Actor: Sprinkler Controller

Schedule Manager -> Schedule Manager: Timer triggers (every 5 min)
Schedule Manager -> Decision Engine: Calculate schedule
Decision Engine -> Zone Repository: Get all active zones
loop For each zone
    Decision Engine -> Sensor Service: Get current conditions
    Decision Engine -> Weather Service: Get forecast
    Decision Engine -> ML Engine: Predict moisture (optional)
    Decision Engine -> Decision Engine: Calculate irrigation decision
    alt Irrigation Required
        Decision Engine -> Schedule Manager: Create irrigation event
    end
end
Schedule Manager -> Schedule Manager: Resolve conflicts
Schedule Manager -> Schedule Manager: Optimize schedule

... Time passes ...

Schedule Manager -> Schedule Manager: Timer: event due
Schedule Manager -> Sprinkler Service: Execute event
Sprinkler Service -> MQTT Broker: Publish command\n(topic: irrigation/sprinkler/{id}/command)
MQTT Broker -> Sprinkler Controller: Deliver command
Sprinkler Controller -> Sprinkler Controller: Activate valve
Sprinkler Controller -> MQTT Broker: Publish status\n(topic: irrigation/sprinkler/{id}/status)
MQTT Broker -> Sprinkler Service: Deliver status
Sprinkler Service -> Event Repository: Update event status
Sprinkler Service -> Sprinkler Service: Start flow monitoring

... Irrigation in progress ...

Schedule Manager -> Schedule Manager: Timer: event should end
Schedule Manager -> Sprinkler Service: Stop irrigation
Sprinkler Service -> MQTT Broker: Publish stop command
MQTT Broker -> Sprinkler Controller: Deliver command
Sprinkler Controller -> Sprinkler Controller: Close valve
Sprinkler Controller -> MQTT Broker: Publish status (stopped)
MQTT Broker -> Sprinkler Service: Deliver status
Sprinkler Service -> Event Repository: Mark event complete
```

### 3.3 Anomaly Detection and Alert Flow

```
Component: Sensor Service
Component: Anomaly Detector
Component: Alert Service
Component: Notification Gateway
Actor: Maintenance Team
Actor: Admin User

Sensor Service -> Sensor Service: New reading received
Sensor Service -> Anomaly Detector: Check reading
Anomaly Detector -> Anomaly Detector: Extract features
Anomaly Detector -> Anomaly Detector: Run ML model
alt Anomaly Detected
    Anomaly Detector --> Sensor Service: Anomaly: STUCK_VALUE
    Sensor Service -> Alert Service: Create alert(\n  type=SENSOR_MALFUNCTION,\n  severity=HIGH,\n  sensor_id=...)
    Alert Service -> Alert Service: Evaluate alert rules
    Alert Service -> Alert Service: Determine recipients
    Alert Service -> Notification Gateway: Send email
    Notification Gateway -> Maintenance Team: Email notification
    Alert Service -> Notification Gateway: Send SMS
    Notification Gateway -> Admin User: SMS notification
    Alert Service -> Alert Service: Log alert
    
    ... Later ...
    
    Admin User -> Alert Service: Acknowledge alert
    Alert Service -> Alert Service: Update alert status
    
    ... Even later ...
    
    Maintenance Team -> Sensor Service: Sensor repaired
    Sensor Service -> Alert Service: Resolve alert
    Alert Service -> Notification Gateway: Send resolution notice
    Notification Gateway -> Admin User: Email: Issue resolved
end
```

### 3.4 User Dashboard Interaction

```
Actor: User
Component: Web Frontend
Component: API Gateway
Component: Authentication Service
Component: Sensor Service
Component: Zone Service
Component: WebSocket Server

User -> Web Frontend: Open dashboard
Web Frontend -> API Gateway: GET /api/auth/me\n(Authorization: Bearer token)
API Gateway -> Authentication Service: Validate token
Authentication Service --> API Gateway: User info
API Gateway --> Web Frontend: User data
Web Frontend -> API Gateway: GET /api/zones
API Gateway -> Zone Service: Get all zones
Zone Service --> API Gateway: Zone list
API Gateway --> Web Frontend: Zone data
Web Frontend -> Web Frontend: Render zones

Web Frontend -> WebSocket Server: Connect (wss://...)
WebSocket Server -> WebSocket Server: Authenticate
WebSocket Server -> Web Frontend: Connection established

loop Real-time updates
    Sensor Service -> WebSocket Server: New sensor reading
    WebSocket Server -> Web Frontend: Push update (JSON)
    Web Frontend -> Web Frontend: Update UI
end

User -> Web Frontend: Click "Manual Irrigation"
Web Frontend -> Web Frontend: Show modal
User -> Web Frontend: Select zone, duration, submit
Web Frontend -> API Gateway: POST /api/irrigation/manual\n{ zone_id, duration, flow_rate }
API Gateway -> Schedule Manager: Create manual event
Schedule Manager -> Sprinkler Service: Execute immediately
Sprinkler Service --> Schedule Manager: Started
Schedule Manager --> API Gateway: Event created
API Gateway --> Web Frontend: Success
Web Frontend -> Web Frontend: Show success message
WebSocket Server -> Web Frontend: Push: Sprinkler activated
Web Frontend -> Web Frontend: Update zone status
```

---

## 4. Component Interaction

### 4.1 Data Flow Diagram

```
┌──────────────┐
│ IoT Sensors  │
└──────┬───────┘
       │ LoRaWAN
       ▼
┌──────────────┐      ┌──────────────┐
│LoRaWAN       │      │  Weather API │
│Gateway       │      └──────┬───────┘
└──────┬───────┘             │ HTTPS
       │ MQTT                │
       ▼                     ▼
┌─────────────────────────────────────┐
│        MQTT Broker (Mosquitto)      │
└─────────────┬───────────────────────┘
              │ Subscribe
              ▼
┌─────────────────────────────────────┐
│      Sensor Service (Python)        │
├─────────────────────────────────────┤
│ - Validate readings                 │
│ - Detect anomalies                  │
│ - Store in InfluxDB                 │
│ - Cache in Redis                    │
│ - Trigger alerts if needed          │
└─────────────┬───────────────────────┘
              │
              ├──────┐
              ▼      ▼
    ┌─────────────┐ ┌──────────┐
    │  InfluxDB   │ │  Redis   │
    │ (Time Series│ │ (Cache)  │
    └─────────────┘ └──────────┘
              │
              │ Query
              ▼
┌─────────────────────────────────────┐
│  Irrigation Decision Engine         │
├─────────────────────────────────────┤
│ - Fetch sensor data                 │
│ - Fetch weather forecast            │
│ - Get plant requirements            │
│ - Run ML predictions                │
│ - Calculate irrigation needs        │
│ - Generate optimal schedule         │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│      Schedule Manager               │
├─────────────────────────────────────┤
│ - Maintain irrigation schedule      │
│ - Resolve conflicts                 │
│ - Trigger execution at right time   │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│   Sprinkler Control Service         │
├─────────────────────────────────────┤
│ - Send MQTT commands to sprinklers  │
│ - Monitor flow rates                │
│ - Detect clogs                      │
│ - Log irrigation events             │
└─────────────┬───────────────────────┘
              │ MQTT Publish
              ▼
┌─────────────────────────────────────┐
│        MQTT Broker                  │
└─────────────┬───────────────────────┘
              │ MQTT Subscribe
              ▼
┌─────────────────────────────────────┐
│    Sprinkler Controllers (IoT)      │
└─────────────────────────────────────┘

         ┌───────────────┐
         │  PostgreSQL   │
         │  (Main DB)    │
         └───────┬───────┘
                 │
      ┌──────────┼──────────┐
      ▼          ▼          ▼
┌───────────┐ ┌──────┐ ┌─────────┐
│  Zone     │ │Plant │ │Sprinkler│
│Repository │ │Repo  │ │  Repo   │
└───────────┘ └──────┘ └─────────┘
      │          │          │
      └──────────┼──────────┘
                 │
      ┌──────────┴──────────┐
      ▼                     ▼
┌─────────────┐    ┌─────────────┐
│  Decision   │    │  Schedule   │
│  Engine     │    │  Manager    │
└─────────────┘    └─────────────┘

┌─────────────────────────────────────┐
│        FastAPI Gateway              │
├─────────────────────────────────────┤
│ - REST API endpoints                │
│ - WebSocket for real-time updates   │
│ - Authentication & authorization    │
└─────────────┬───────────────────────┘
              │ HTTPS / WSS
              ▼
┌─────────────────────────────────────┐
│        Web Frontend (React)         │
│        Mobile App (React Native)    │
└─────────────────────────────────────┘
```

### 4.2 Process Communication

**Synchronous Communication:**
- Web Frontend ↔ API Gateway: REST over HTTPS
- API Gateway ↔ Services: In-process function calls (same Python process) or REST if microservices
- Services ↔ Repositories: In-process function calls
- Repositories ↔ Databases: Database protocol (PostgreSQL wire protocol, InfluxDB HTTP API)

**Asynchronous Communication:**
- IoT Devices → Server: MQTT (publish/subscribe)
- Server → IoT Devices: MQTT (publish/subscribe)
- Services → Services: RabbitMQ message queue for long-running tasks
- Server → Web Clients: WebSocket for real-time updates

**Inter-Process Communication Mechanisms:**

1. **MQTT (IoT Communication)**
   - Lightweight pub/sub protocol
   - QoS levels for reliability
   - Topics for routing

2. **RabbitMQ (Task Queue)**
   - For asynchronous task processing
   - ML model training
   - Report generation
   - Batch operations

3. **Redis (Caching & Pub/Sub)**
   - Cache frequently accessed data
   - Pub/sub for internal events
   - Session storage

4. **WebSocket (Real-time Updates)**
   - Push updates to web dashboard
   - Live sensor readings
   - Alert notifications

---

## 5. Design Patterns

### 5.1 Repository Pattern

**Purpose**: Abstract data access logic from business logic

**Implementation**:
```python
class IRepository(ABC, Generic[T]):
    @abstractmethod
    def get_by_id(self, id: UUID) -> Optional[T]:
        pass
    
    @abstractmethod
    def get_all(self) -> List[T]:
        pass
    
    @abstractmethod
    def add(self, entity: T) -> T:
        pass
    
    @abstractmethod
    def update(self, entity: T) -> T:
        pass
    
    @abstractmethod
    def delete(self, id: UUID) -> bool:
        pass

class SensorRepository(IRepository[Sensor]):
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def get_by_id(self, sensor_id: UUID) -> Optional[Sensor]:
        return self.db.query(SensorModel).filter(
            SensorModel.id == sensor_id
        ).first()
    
    # ... other methods
```

**Benefits**:
- Testability (easy to mock)
- Separation of concerns
- Database-agnostic business logic

### 5.2 Service Layer Pattern

**Purpose**: Encapsulate business logic in services

**Implementation**:
Services coordinate between repositories, perform business logic, and don't directly access databases.

**Benefits**:
- Single Responsibility Principle
- Reusable business logic
- Transaction management

### 5.3 Dependency Injection

**Purpose**: Loose coupling between components

**Implementation**:
```python
class SensorService:
    def __init__(
        self,
        sensor_repo: SensorRepository,
        reading_repo: ReadingRepository,
        message_queue: MessageQueue
    ):
        self.sensor_repo = sensor_repo
        self.reading_repo = reading_repo
        self.mq = message_queue

# Dependencies injected at initialization
sensor_service = SensorService(
    sensor_repo=SensorRepository(db_session),
    reading_repo=ReadingRepository(influx_client),
    message_queue=RabbitMQQueue()
)
```

**Benefits**:
- Testability
- Flexibility
- Loose coupling

### 5.4 Observer Pattern

**Purpose**: Notify interested parties of events

**Implementation**:
Used in alert system - when anomaly detected, all registered observers (notification channels) are notified.

```python
class AlertService:
    def __init__(self):
        self.observers: List[NotificationChannel] = []
    
    def register_observer(self, observer: NotificationChannel):
        self.observers.append(observer)
    
    def send_alert(self, alert: Alert):
        for observer in self.observers:
            observer.notify(alert)
```

### 5.5 Strategy Pattern

**Purpose**: Select algorithm at runtime

**Implementation**:
Different irrigation strategies based on zone type (garden vs orchard), plant type, season.

```python
class IrrigationStrategy(ABC):
    @abstractmethod
    def calculate_water_needs(self, zone: IrrigationZone) -> float:
        pass

class GardenIrrigationStrategy(IrrigationStrategy):
    def calculate_water_needs(self, zone: IrrigationZone) -> float:
        # Garden-specific logic
        pass

class OrchardIrrigationStrategy(IrrigationStrategy):
    def calculate_water_needs(self, zone: IrrigationZone) -> float:
        # Orchard-specific logic
        pass

class DecisionEngine:
    def __init__(self):
        self.strategies = {
            ZoneType.GARDEN: GardenIrrigationStrategy(),
            ZoneType.ORCHARD: OrchardIrrigationStrategy()
        }
    
    def calculate_needs(self, zone: IrrigationZone) -> float:
        strategy = self.strategies[zone.zone_type]
        return strategy.calculate_water_needs(zone)
```

### 5.6 Factory Pattern

**Purpose**: Create objects without specifying exact class

**Implementation**:
Creating different types of notifications (Email, SMS, Push).

```python
class NotificationFactory:
    @staticmethod
    def create(channel_type: ChannelType) -> NotificationChannel:
        if channel_type == ChannelType.EMAIL:
            return EmailNotificationChannel()
        elif channel_type == ChannelType.SMS:
            return SMSNotificationChannel()
        elif channel_type == ChannelType.PUSH:
            return PushNotificationChannel()
        else:
            raise ValueError(f"Unknown channel type: {channel_type}")
```

### 5.7 Singleton Pattern

**Purpose**: Ensure only one instance exists

**Implementation**:
Database connection pool, MQTT client, configuration manager.

```python
class ConfigManager:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.config = self._load_config()
            self.initialized = True
```

### 5.8 Command Pattern

**Purpose**: Encapsulate requests as objects

**Implementation**:
Irrigation commands (start, stop, adjust flow rate).

```python
class Command(ABC):
    @abstractmethod
    def execute(self) -> Result:
        pass
    
    @abstractmethod
    def undo(self) -> Result:
        pass

class StartIrrigationCommand(Command):
    def __init__(self, sprinkler_id: UUID, flow_rate: float):
        self.sprinkler_id = sprinkler_id
        self.flow_rate = flow_rate
    
    def execute(self) -> Result:
        # Send MQTT command to start sprinkler
        pass
    
    def undo(self) -> Result:
        # Send MQTT command to stop sprinkler
        pass
```

### 5.9 Chain of Responsibility

**Purpose**: Pass request along chain of handlers

**Implementation**:
Alert escalation - if not acknowledged, escalate to next level.

```python
class AlertHandler(ABC):
    def __init__(self):
        self.next_handler: Optional[AlertHandler] = None
    
    def set_next(self, handler: 'AlertHandler'):
        self.next_handler = handler
        return handler
    
    @abstractmethod
    def handle(self, alert: Alert) -> bool:
        pass

class MaintenanceTeamHandler(AlertHandler):
    def handle(self, alert: Alert) -> bool:
        if alert.severity <= Severity.MEDIUM:
            # Notify maintenance team
            return True
        elif self.next_handler:
            return self.next_handler.handle(alert)
        return False

class ManagerHandler(AlertHandler):
    def handle(self, alert: Alert) -> bool:
        if alert.severity == Severity.HIGH:
            # Notify manager
            return True
        elif self.next_handler:
            return self.next_handler.handle(alert)
        return False
```

---

## Summary

This document provides a comprehensive software architecture design for the automated irrigation system. The design emphasizes:

1. **Separation of Concerns**: Clear boundaries between layers
2. **Scalability**: Microservices architecture allows independent scaling
3. **Maintainability**: Well-organized code with clear responsibilities
4. **Testability**: Dependency injection and interfaces enable easy testing
5. **Reliability**: Asynchronous communication for resilience
6. **Real-time Capabilities**: WebSocket and MQTT for instant updates
7. **Intelligence**: ML components seamlessly integrated

The class diagrams show how different components interact, while sequence diagrams illustrate the system's dynamic behavior. Design patterns are applied thoughtfully to solve specific problems and improve code quality.

