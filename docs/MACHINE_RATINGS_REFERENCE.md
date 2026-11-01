# IndustrialVerse AI — Master Machine Ratings Reference Guide
**Document ID:** `IV-SPEC-MASTER-10-MACHINES`  
**Purpose:** Certified engineering nameplate baseline ratings, safe operating bounds, and engineering standards for all 10 industrial machines across IndustrialVerse AI.

> **Use this document to:**  
> 1. Look up the exact certified values when adding or registering any custom machine.  
> 2. Ensure your custom machines have certified safety boundaries so critical log files trigger proper alarms instead of contaminating the baseline.

---

## Quick Machine Index
1. [Conveyor Belt Line-1 (`MCH-C001`)](#1-conveyor-belt-line-1-mch-c001)
2. [Steam Turbine T1 (`MCH-T001`)](#2-steam-turbine-t1-mch-t001)
3. [Centrifugal Pump P1 (`MCH-P001`)](#3-centrifugal-pump-p1-mch-p001)
4. [Electric Drive Motor M1 (`MCH-E001`)](#4-electric-drive-motor-m1-mch-e001)
5. [Hydraulic Press HP-99 (`MCH-H001`)](#5-hydraulic-press-hp-99-mch-h001)
6. [CNC Milling Center X1 (`MCH-M001`)](#6-cnc-milling-center-x1-mch-m001)
7. [Screw Air Compressor AC-01 (`MCH-A001`)](#7-screw-air-compressor-ac-01-mch-a001)
8. [High-Pressure Steam Boiler B1 (`MCH-B001`)](#8-high-pressure-steam-boiler-b1-mch-b001)
9. [Diesel Power Generator DG-500 (`MCH-G001`)](#9-diesel-power-generator-dg-500-mch-g001)
10. [Flow Control Valve CV-12 (`MCH-V001`)](#10-flow-control-valve-cv-12-mch-v001)

---

### 1. Conveyor Belt Line-1 (`MCH-C001`)
* **Category:** Continuous Intralogistics & Bulk Material Handling  
* **Manufacturer:** Siemens Intralogistics · Model `SC-400X`  
* **Matching Test Logs:** `01_conveyor_belt_normal.csv`, `01_conveyor_belt_warning.csv`, `01_conveyor_belt_critical.csv`

| Parameter Name | Normal Rated | Min Safe | Max Safe | Unit | Engineering Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`belt_speed`** | `2.5` | `1.0` | `4.0` | `m/s` | Normal line transfer speed; drop $< 1.0$ indicates drive belt slippage or jam. |
| **`motor_current`** | `12.0` | `3.0` | `18.0` | `A` | Continuous operating amperage; current $> 18\text{ A}$ indicates mechanical overloading. |
| **`temperature`** | `42.0` | `10.0` | `70.0` | `°C` | Roller bearing temperature; $> 70^\circ\text{C}$ causes lubricant thermal degradation. |
| **`belt_tension`** | `800.0` | `450.0` | `1200.0` | `N` | Take-up carriage tension; $< 450\text{ N}$ glazes drive pulleys, $> 1200\text{ N}$ tears splice. |
| **`vibration`** | `1.2` | `0.0` | `4.0` | `mm/s` | Drive assembly vibration velocity (ISO 10816-3 Class I/II). Above $4.0\text{ mm/s}$ is warning. |
| **`load_weight`** | `450.0` | `0.0` | `800.0` | `kg` | Mass on conveyor belt; $> 800\text{ kg}$ threatens drive motor stall and frame warping. |
| **`voltage`** | `400.0` | `380.0` | `420.0` | `V` | 3-phase line supply voltage ($\pm 5\%$ tolerance band). |

---

### 2. Steam Turbine T1 (`MCH-T001`)
* **Category:** Thermal Power Co-generation  
* **Manufacturer:** General Electric Power · Model `ST-9000`  
* **Matching Test Logs:** `02_steam_turbine_normal.csv`, `02_steam_turbine_warning.csv`, `02_steam_turbine_critical.csv`

| Parameter Name | Normal Rated | Min Safe | Max Safe | Unit | Engineering Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`rpm`** | `3000.0` | `2800.0` | `3200.0` | `RPM` | Synchronous grid frequency speed; $> 3200\text{ RPM}$ trips centrifugal overspeed bolts. |
| **`steam_pressure`** | `320.0` | `250.0` | `380.0` | `PSI` | Throttle steam pressure; $> 380\text{ PSI}$ exceeds high-pressure casing limits. |
| **`casing_temp`** | `195.0` | `150.0` | `230.0` | `°C` | High-pressure casing metal temp; thermal gradients $> 230^\circ\text{C}$ cause rotor rub. |
| **`steam_inlet_temp`** | `480.0` | `400.0` | `540.0` | `°C` | Superheated steam throttle; $< 400^\circ\text{C}$ produces liquid droplet blade pitting. |
| **`vibration`** | `3.5` | `0.0` | `7.5` | `mm/s` | Stage 2 rotor bearing vibration velocity (ISO 10816-3 Zone C boundary). |
| **`generator_current`**| `175.0` | `50.0` | `220.0` | `A` | Alternator stator phase current; $> 220\text{ A}$ causes stator coil insulation degradation. |
| **`voltage`** | `11000.0`| `10500.0`| `11500.0`| `V` | Alternator medium generation voltage. |

---

### 3. Centrifugal Pump P1 (`MCH-P001`)
* **Category:** Industrial Fluid Circulation & Heat Exchanger Cooling  
* **Manufacturer:** Grundfos Industrial · Model `CR-120`  
* **Matching Test Logs:** `03_centrifugal_pump_normal.csv`, `03_centrifugal_pump_warning.csv`, `03_centrifugal_pump_critical.csv`

| Parameter Name | Normal Rated | Min Safe | Max Safe | Unit | Engineering Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`rpm`** | `2900.0` | `2600.0` | `3100.0` | `RPM` | Impeller rotational drive speed. |
| **`discharge_pressure`**| `115.0` | `80.0` | `145.0` | `PSI` | Fluid head pressure; drop below $80\text{ PSI}$ indicates suction cavitation or impeller wear. |
| **`flow_rate`** | `120.0` | `80.0` | `150.0` | `m³/h` | Volumetric coolant delivery rate; starves plant heat exchangers if $< 80\text{ m}^3/\text{h}$. |
| **`casing_temp`** | `68.0` | `20.0` | `88.0` | `°C` | Volute seal chamber temperature; $> 88^\circ\text{C}$ destroys mechanical seal faces. |
| **`vibration`** | `2.2` | `0.0` | `5.5` | `mm/s` | Impeller housing vibration; spikes signal cavitation erosion or bent shaft. |
| **`motor_current`** | `25.0` | `5.0` | `34.0` | `A` | Pump motor full-load current; $> 34\text{ A}$ indicates fluid viscous drag or impeller rub. |

---

### 4. Electric Drive Motor M1 (`MCH-E001`)
* **Category:** Continuous Electromechanical Drive  
* **Manufacturer:** ABB Drives · Model `M3BP-315`  
* **Matching Test Logs:** `04_electric_motor_normal.csv`, `04_electric_motor_warning.csv`, `04_electric_motor_critical.csv`

| Parameter Name | Normal Rated | Min Safe | Max Safe | Unit | Engineering Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`rpm`** | `1450.0` | `1380.0` | `1550.0` | `RPM` | Induction motor full-load speed under 50Hz supply. |
| **`winding_temp`** | `85.0` | `30.0` | `125.0` | `°C` | Stator copper winding temp (NEMA Class F). Over $125^\circ\text{C}$ cuts insulation life in half. |
| **`bearing_temp`** | `65.0` | `20.0` | `95.0` | `°C` | Drive-end bearing temperature; $> 95^\circ\text{C}$ causes grease separation and raceway spalling. |
| **`vibration`** | `2.0` | `0.0` | `4.8` | `mm/s` | Drive housing vibration (ISO 10816-3 Class II). Over $4.8\text{ mm/s}$ indicates shaft unbalance. |
| **`motor_current`** | `38.0` | `5.0` | `50.0` | `A` | Operating phase current; sustained $> 50\text{ A}$ triggers electrical overload protection. |
| **`voltage`** | `400.0` | `380.0` | `420.0` | `V` | 3-phase balanced incoming power line voltage. |

---

### 5. Hydraulic Press HP-99 (`MCH-H001`)
* **Category:** Heavy Metal Stamping & Forging  
* **Manufacturer:** Schuler Metalforming · Model `HP-1200T`  
* **Matching Test Logs:** `05_hydraulic_press_normal.csv`, `05_hydraulic_press_warning.csv`, `05_hydraulic_press_critical.csv`

| Parameter Name | Normal Rated | Min Safe | Max Safe | Unit | Engineering Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`hydraulic_pressure`**| `200.0` | `150.0` | `260.0` | `bar` | Main ram hydraulic line pressure; $> 260\text{ bar}$ risks hydraulic line and manifold rupture. |
| **`oil_temp`** | `48.0` | `20.0` | `75.0` | `°C` | Hydraulic reservoir oil temperature; $> 75^\circ\text{C}$ thins viscosity and cooks piston seals. |
| **`cycle_time`** | `12.0` | `7.0` | `19.0` | `s` | Full press stroke cycle; $> 19\text{ s}$ signals proportional spool valve sticking or bypass leak. |
| **`vibration`** | `1.5` | `0.0` | `4.2` | `mm/s` | Main hydraulic pump and valve block vibration. |
| **`motor_current`** | `45.0` | `10.0` | `60.0` | `A` | Hydraulic pump induction motor current draw. |
| **`ram_displacement`** | `350.0` | `300.0` | `380.0` | `mm` | Linear ram stroke travel depth. |

---

### 6. CNC Milling Center X1 (`MCH-M001`)
* **Category:** High-Precision 5-Axis Machining  
* **Manufacturer:** DMG MORI · Model `DMU-50`  
* **Matching Test Logs:** `06_cnc_milling_center_normal.csv`, `06_cnc_milling_center_warning.csv`, `06_cnc_milling_center_critical.csv`

| Parameter Name | Normal Rated | Min Safe | Max Safe | Unit | Engineering Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`spindle_rpm`** | `8000.0` | `6500.0` | `10000.0`| `RPM` | High-speed ceramic bearing electro-spindle rotation rate. |
| **`spindle_temp`** | `38.0` | `15.0` | `62.0` | `°C` | Spindle nose temperature; $> 62^\circ\text{C}$ introduces thermal axis growth and part scrap. |
| **`feed_rate`** | `1200.0` | `400.0` | `2200.0` | `mm/min`| Linear cutting feed speed. |
| **`vibration`** | `0.8` | `0.0` | `3.2` | `mm/s` | Tool-tip regenerative chatter vibration; $> 3.2\text{ mm/s}$ ruins tolerance and breaks inserts. |
| **`motor_current`** | `16.0` | `3.0` | `26.0` | `A` | Spindle drive current draw. |
| **`coolant_pressure`**| `5.0` | `2.5` | `8.0` | `bar` | Through-spindle high-pressure cutting fluid; $< 2.5\text{ bar}$ burns expensive carbide tooling. |

---

### 7. Screw Air Compressor AC-01 (`MCH-A001`)
* **Category:** Pneumatic Instrument Air Generation  
* **Manufacturer:** Atlas Copco · Model `GA-75`  
* **Matching Test Logs:** `07_air_compressor_normal.csv`, `07_air_compressor_warning.csv`, `07_air_compressor_critical.csv`

| Parameter Name | Normal Rated | Min Safe | Max Safe | Unit | Engineering Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`discharge_pressure`**| `125.0` | `90.0` | `150.0` | `PSI` | Plant delivery pressure; $> 150\text{ PSI}$ lifts mechanical ASME pressure relief valve. |
| **`air_temp`** | `82.0` | `40.0` | `105.0` | `°C` | Compressed air discharge temperature; $> 105^\circ\text{C}$ trips automated high-temp safety switch. |
| **`oil_temp`** | `74.0` | `35.0` | `98.0` | `°C` | Internal separator oil temperature. |
| **`vibration`** | `1.8` | `0.0` | `4.5` | `mm/s` | Male/female twin-screw rotor vibration. |
| **`motor_current`** | `65.0` | `15.0` | `85.0` | `A` | Compressor main induction motor amperage. |
| **`flow_rate`** | `450.0` | `320.0` | `520.0` | `CFM` | Free Air Delivery (FAD) plant delivery volume. |

---

### 8. High-Pressure Steam Boiler B1 (`MCH-B001`)
* **Category:** Central Plant Thermal Energy & Steam Generation  
* **Manufacturer:** Babcock & Wilcox · Model `FM-2000`  
* **Matching Test Logs:** `08_industrial_boiler_normal.csv`, `08_industrial_boiler_warning.csv`, `08_industrial_boiler_critical.csv`

| Parameter Name | Normal Rated | Min Safe | Max Safe | Unit | Engineering Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`steam_pressure`** | `250.0` | `180.0` | `300.0` | `PSI` | Steam drum operating pressure; $> 300\text{ PSI}$ triggers emergency steam blow-off. |
| **`steam_temp`** | `210.0` | `160.0` | `235.0` | `°C` | Saturated steam generation temperature. |
| **`flue_gas_temp`** | `160.0` | `120.0` | `210.0` | `°C` | Exhaust stack temp; $> 210^\circ\text{C}$ indicates heavy soot build-up on fire tubes. |
| **`feedwater_flow`** | `15.0` | `10.0` | `22.0` | `m³/h` | Boiler makeup water delivery rate; $< 10\text{ m}^3/\text{h}$ risks catastrophic dry-fire explosion. |
| **`fuel_flow`** | `320.0` | `150.0` | `420.0` | `kg/h` | Natural gas fuel firing flow rate. |
| **`fan_vibration`** | `1.4` | `0.0` | `4.5` | `mm/s` | Induced Draft (ID) combustion flue fan vibration. |

---

### 9. Diesel Power Generator DG-500 (`MCH-G001`)
* **Category:** Emergency Standby Power Generation  
* **Manufacturer:** Caterpillar Energy · Model `CAT-3512B`  
* **Matching Test Logs:** `09_power_generator_normal.csv`, `09_power_generator_warning.csv`, `09_power_generator_critical.csv`

| Parameter Name | Normal Rated | Min Safe | Max Safe | Unit | Engineering Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`rpm`** | `1500.0` | `1420.0` | `1580.0` | `RPM` | Crankshaft rotational speed required for 50Hz grid AC frequency. |
| **`output_voltage`** | `400.0` | `375.0` | `425.0` | `V` | Alternator 3-phase line-to-line output voltage. |
| **`output_current`** | `220.0` | `30.0` | `285.0` | `A` | Generator electrical load current; $> 285\text{ A}$ trips emergency thermal magnetic breaker. |
| **`stator_temp`** | `78.0` | `25.0` | `115.0` | `°C` | Alternator copper stator winding temp; $> 115^\circ\text{C}$ threatens catastrophic dielectric breakdown. |
| **`bearing_vibration`**| `2.1` | `0.0` | `5.5` | `mm/s` | Drive-end alternator bearing vibration (ISO 10816-3). |
| **`frequency`** | `50.0` | `47.5` | `52.5` | `Hz` | AC line frequency; drift past $\pm 2.5\text{ Hz}$ damages factory electronic controls. |

---

### 10. Flow Control Valve CV-12 (`MCH-V001`)
* **Category:** Precision Chemical & Fluid Process Modulation  
* **Manufacturer:** Emerson Fisher · Model `GX-200`  
* **Matching Test Logs:** `10_control_valve_normal.csv`, `10_control_valve_warning.csv`, `10_control_valve_critical.csv`

| Parameter Name | Normal Rated | Min Safe | Max Safe | Unit | Engineering Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`valve_position`** | `65.0` | `20.0` | `75.0` | `%` | Percentage stem stroke opening; $> 75\%$ indicates stem friction hunting or valve sizing strain. |
| **`inlet_pressure`** | `95.0` | `75.0` | `115.0` | `PSI` | Upstream fluid process pressure; $> 115\text{ PSI}$ indicates fluid line congestion or blockage. |
| **`outlet_pressure`** | `45.0` | `38.0` | `55.0` | `PSI` | Delivered downstream fluid pressure; $< 38\text{ PSI}$ starves downstream chemical reactors. |
| **`fluid_temp`** | `52.0` | `20.0` | `70.0` | `°C` | Chemical process fluid temperature. |
| **`flow_rate`** | `85.0` | `75.0` | `100.0` | `m³/h` | Regulated volumetric fluid delivery rate; $< 75\text{ m}^3/\text{h}$ signals process delivery throttling. |
| **`actuator_pressure`**| `4.2` | `3.2` | `5.0` | `bar` | Pneumatic diaphragm control air; $< 3.2\text{ bar}$ causes stem hunting, stick-slip, or lockup. |

---
*Reference certified by IndustrialVerse AI Core Engineering. Compliant with ISO 10816-3, NEMA MG-1, and ASME BPVC Section VIII.*
