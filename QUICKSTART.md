# Industrial IoT Platform - Quick Start Guide

> **Get your IIoT platform running in 10 minutes!**

This guide will help you set up the Industrial IoT platform locally for development and testing.

---

## 🚀 Prerequisites

Before you begin, ensure you have the following installed:

| Tool | Version | Purpose |
|------|---------|---------|
| **Docker** | 20.10+ | Container runtime |
| **Docker Compose** | 2.0+ | Multi-container orchestration |
| **Git** | 2.0+ | Version control |
| **Python** | 3.9+ | Backend development (optional) |
| **Node.js** | 18+ | Frontend development (optional) |

### Verify Installation

```bash
# Check Docker
docker --version

# Check Docker Compose
docker-compose --version

# Check Git
git --version
```

---

## 📥 Step 1: Clone the Repository

```bash
git clone https://github.com/adeshma05/adeshma05.git
iiot-platform/
cd iiot-platform
```

---

## 🐳 Step 2: Start Core Services

The platform uses Docker Compose to manage all services. Start the core infrastructure:

```bash
# Start all core services
docker-compose -f docker-compose.core.yml up -d
```

This will start:
- ✅ **Zookeeper** (Required by Kafka)
- ✅ **Apache Kafka** (Event streaming)
- ✅ **Mosquitto** (MQTT broker)
- ✅ **TimescaleDB** (Time-series database)
- ✅ **MongoDB** (Document storage)
- ✅ **Kafka UI** (Web interface for Kafka)
- ✅ **Node-RED** (Low-code development)
- ✅ **Prometheus** (Metrics collection)
- ✅ **Grafana** (Visualization)
- ✅ **Keycloak** (Authentication)
- ✅ **Kong** (API Gateway)

### Verify Services

```bash
# Check running containers
docker-compose -f docker-compose.core.yml ps

# View logs for a specific service
docker-compose -f docker-compose.core.yml logs kafka
```

---

## 🌐 Step 3: Access Web Interfaces

Once all services are running, you can access these web interfaces:

| Service | URL | Credentials |
|---------|-----|-------------|
| **Grafana** | [http://localhost:3000](http://localhost:3000) | admin/admin |
| **Kafka UI** | [http://localhost:8080](http://localhost:8080) | - |
| **Node-RED** | [http://localhost:1880](http://localhost:1880) | - |
| **Keycloak** | [http://localhost:8081](http://localhost:8081) | admin/admin |
| **Kong Admin** | [http://localhost:8001](http://localhost:8001) | - |
| **Prometheus** | [http://localhost:9090](http://localhost:9090) | - |

---

## 🏗️ Step 4: Initialize Database

The TimescaleDB database needs to be initialized with the IIoT schema:

```bash
# Copy initialization scripts to the container
docker cp cloud/timescaledb/init/01-create-database.sql iiot-timescaledb:/docker-entrypoint-initdb.d/
docker cp cloud/timescaledb/init/02-create-hypertables.sql iiot-timescaledb:/docker-entrypoint-initdb.d/

# Restart TimescaleDB to apply initialization
docker-compose -f docker-compose.core.yml restart timescaledb
```

Alternatively, you can connect to TimescaleDB and run the scripts manually:

```bash
# Connect to TimescaleDB
docker exec -it iiot-timescaledb psql -U postgres -d iiot

# Run the initialization scripts
\i /docker-entrypoint-initdb.d/01-create-database.sql
\i /docker-entrypoint-initdb.d/02-create-hypertables.sql
```

---

## 📦 Step 5: Start Microservices

Now let's start the Asset Service (our first microservice):

```bash
# Build the Asset Service image
docker-compose build asset-service

# Start the Asset Service
docker-compose up -d asset-service
```

### Test the Asset Service

```bash
# Check if it's running
docker-compose ps asset-service

# Test the health endpoint
curl http://localhost:8002/api/health/

# Create a test asset
curl -X POST http://localhost:8002/api/assets/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Machine 001",
    "type": "machine",
    "location": "Factory A, Line 1",
    "description": "Test machine for development"
  }'

# List all assets
curl http://localhost:8002/api/assets/
```

---

## 🌟 Step 6: Start Edge Gateway

The edge gateway connects to devices and forwards data to the platform:

```bash
# Build the Edge Gateway image
docker-compose build edge-gateway

# Start the Edge Gateway
docker-compose up -d edge-gateway
```

### Configure Edge Gateway

Edit `edge/gateway/.env` to configure your gateway:

```ini
# Gateway identification
GATEWAY_ID=edge-gateway-001
GATEWAY_NAME=Edge Gateway 001
GATEWAY_LOCATION=Factory A

# MQTT Configuration
MQTT_ENABLED=true
MQTT_BROKER=mosquitto
MQTT_PORT=1883

# Kafka Configuration
KAFKA_ENABLED=true
KAFKA_BOOTSTRAP_SERVERS=kafka:9092

# Protocol Configuration
MODBUS_ENABLED=false
OPCUA_ENABLED=false
```

---

## 📊 Step 7: Set Up Monitoring

### Import Grafana Dashboards

1. Go to [http://localhost:3000](http://localhost:3000)
2. Login with `admin/admin`
3. Add TimescaleDB as a data source:
   - URL: `http://timescaledb:5432`
   - Database: `iiot`
   - User: `postgres`
   - Password: `password`
4. Import the IIoT dashboard (JSON files in `scripts/monitoring/grafana/dashboards/`)

### Create Prometheus Alerts

Edit `scripts/monitoring/prometheus/rules.yml` to add your alert rules:

```yaml
groups:
- name: iiot-alerts
  rules:
  - alert: HighAssetTemperature
    expr: asset_temperature > 80
    for: 5m
    labels:
      severity: critical
    annotations:
      summary: "High temperature for asset {{ $labels.asset_id }}"
      description: "Asset {{ $labels.asset_id }} has temperature {{ $value }}°C"
```

---

## 🔌 Step 8: Connect a Device (Simulation)

Let's simulate a device sending data to the platform:

### Option 1: Use MQTT Client

```bash
# Install mosquitto clients (on your host machine)
sudo apt-get install mosquitto-clients

# Publish a test message
mosquitto_pub -h localhost -p 1883 -t "iiot/edge/edge-gateway-001/data" -m '{
  "asset_id": "test-machine-001",
  "timestamp": "2024-07-19T10:00:00Z",
  "metrics": {
    "temperature": 25.5,
    "vibration": 0.5,
    "pressure": 100.0
  }
}'
```

### Option 2: Use Node-RED

1. Go to [http://localhost:1880](http://localhost:1880)
2. Create a new flow:
   - Add an **Inject** node (to trigger messages)
   - Add a **Function** node with this code:
     ```javascript
     msg.topic = "iiot/edge/edge-gateway-001/data";
     msg.payload = {
         asset_id: "test-machine-001",
         timestamp: new Date().toISOString(),
         metrics: {
             temperature: Math.random() * 50 + 20,
             vibration: Math.random() * 2,
             pressure: Math.random() * 200 + 50
         }
     };
     return msg;
     ```
   - Add an **MQTT Out** node
     - Broker: `mosquitto`
     - Port: `1883`
     - Topic: (leave empty, set in function)
3. Deploy the flow
4. Click the Inject node button to send test data

---

## 🎯 Step 9: Verify Data Flow

### Check Kafka

```bash
# List Kafka topics
docker exec -it iiot-kafka kafka-topics --list --bootstrap-server kafka:9092

# Consume messages from a topic
docker exec -it iiot-kafka kafka-console-consumer --bootstrap-server kafka:9092 \
  --topic iiot.asset.data --from-beginning
```

### Check TimescaleDB

```bash
# Connect to TimescaleDB
docker exec -it iiot-timescaledb psql -U postgres -d iiot

# Query asset data
SELECT * FROM iiot.assets LIMIT 10;

# Query time-series metrics
SELECT * FROM iiot.asset_metrics LIMIT 10;
```

### Check Grafana

1. Go to [http://localhost:3000](http://localhost:3000)
2. Create a new dashboard
3. Add a panel with a query like:
   ```sql
   SELECT time_bucket('1 minute', timestamp) as time, avg(value) as avg_temp
   FROM iiot.asset_metrics
   WHERE metric_name = 'temperature'
   GROUP BY time
   ORDER BY time
   ```

---

## 🚀 Step 10: Deploy to Kubernetes (Optional)

For production deployment, use Kubernetes:

```bash
# Create Kubernetes cluster (using Minikube for local testing)
minikube start --driver=docker --cpus=4 --memory=8g

# Apply Kubernetes manifests
kubectl apply -f cloud/k8s/

# Check pods
kubectl get pods -n iiot
```

---

## 📚 Next Steps

Now that you have the platform running, explore these next steps:

### 1. **Develop a New Application**
- Check out the `apps/` directory for application templates
- Start with the Asset Monitoring app

### 2. **Add a New Protocol**
- Add support for a new industrial protocol in `edge/protocols/`
- Example: Add support for BACnet or Profibus

### 3. **Create a Plugin**
- Develop a custom plugin in `plugins/`
- Example: Create a manufacturing-specific plugin

### 4. **Set Up AI/ML**
- Train a predictive maintenance model
- Deploy it to the edge or cloud

### 5. **Scale the Platform**
- Add more edge gateways
- Deploy to multiple regions
- Set up monitoring and alerting

---

## 🆘 Troubleshooting

### Common Issues

#### 1. **Port Already in Use**
```
Error: Address already in use
```
**Solution**: Stop the conflicting service or change the port in `docker-compose.yml`

```bash
# Find and kill the process using the port
sudo lsof -i :3000
kill -9 <PID>
```

#### 2. **Docker Out of Memory**
```
Error: docker: Error response from daemon: could not reserve memory
```
**Solution**: Increase Docker memory allocation or reduce services

#### 3. **Database Connection Failed**
```
Error: Connection refused to timescaledb
```
**Solution**: Check if TimescaleDB is running and wait for it to initialize

```bash
# Check container logs
docker logs iiot-timescaledb

# Wait for database to be ready
docker exec -it iiot-timescaledb pg_isready -U postgres
```

#### 4. **Kafka Not Starting**
```
Error: Kafka server not starting
```
**Solution**: Kafka requires Zookeeper to be running first

```bash
# Check Zookeeper logs
docker logs iiot-zookeeper

# Restart Kafka
docker-compose -f docker-compose.core.yml restart kafka
```

---

## 📖 Documentation

- [Full Roadmap](docs/ROADMAP.md) - Detailed 12-month development plan
- [Architecture](docs/architecture.md) - System architecture overview
- [API Documentation](docs/api/) - REST API documentation
- [Deployment Guide](docs/deployment.md) - Production deployment instructions

---

## 🤝 Community & Support

- **Issues**: [GitHub Issues](https://github.com/adeshma05/adeshma05/issues)
- **Discussions**: [GitHub Discussions](https://github.com/adeshma05/adeshma05/discussions)
- **Email**: support@your-company.com

---

## 🎉 Congratulations!

You now have a **fully functional Industrial IoT platform** running locally! 🎉

The platform includes:
- ✅ Core messaging (Kafka, MQTT)
- ✅ Time-series database (TimescaleDB)
- ✅ Microservices architecture
- ✅ Edge gateway
- ✅ Monitoring and observability
- ✅ Authentication and API Gateway

**Next**: Start developing your first industrial application or connect real devices!
