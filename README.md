# Prototype Logs

A logging solution using the ELK stack (Elasticsearch, Logstash, and Kibana) with Docker Compose, featuring a sample FastAPI application that generates structured logs.

![Main](image.jpg)

## 🔍 What is the ELK Stack?

The **ELK Stack** is a powerful collection of three open-source tools that work together to provide centralized logging and log analysis capabilities:

- **Elasticsearch**: A distributed search and analytics engine that stores and indexes log data
- **Logstash**: A data processing pipeline that ingests, transforms, and forwards logs to Elasticsearch
- **Kibana**: A web interface for visualizing and analyzing log data stored in Elasticsearch

## 🏗️ Architecture Overview

This prototype demonstrates a typical ELK stack deployment:

```mermaid
flowchart LR
    A[Sample App (FastAPI)\nPort 8000\n(HTTP API)] --> B[Logstash\n(Log Processing)\nPort 5044/5514\n(TCP/UDP Log Input)]
    B --> C[Elasticsearch\n(Log Storage)\nPort 9200\n(REST API)]
    D[Kibana\n(Visualization)\nPort 5601\n(Web Interface)] --> C
```

## 🔄 Service Communication

1. **Sample Application** generates structured JSON logs and sends them to Logstash via TCP (port 5044)
2. **Logstash** receives, processes, and forwards logs to Elasticsearch
3. **Elasticsearch** stores and indexes the processed logs
4. **Kibana** connects to Elasticsearch to provide log visualization and analysis

## 📋 Prerequisites

- Docker Engine (20.10+)
- Docker Compose (2.0+)
- At least 4GB of available RAM
- At least 2GB of free disk space

## ⚙️ Installation

### Clone and Start the Environment

Clone the repository and navigate to the project directory.

```bash
git clone git@github.com:tyronejosee/prototype_logs.git
cd prototype_logs
```

Start all services with Docker Compose.

```bash
docker-compose up -d
```

Check service status.

```bash
docker-compose ps
```

### 2. Verify Services are Running

Wait for all services to be healthy (this may take 2-3 minutes):

Watch the logs during startup.

```bash
docker-compose logs -f
```

Check individual service health.

```bash
docker-compose ps
```

Expected output should show all services as "Up" and "healthy".

### 3. Access the Services

| Service | URL | Purpose |
|---------|-----|---------|
| **Sample App** | <http://localhost:8000> | FastAPI application with log generation |
| **Kibana** | <http://localhost:5601> | Log visualization and analysis |
| **Elasticsearch** | <http://localhost:9200> | Direct API access (optional) |

## 🧪 Using the Prototype

### Generating Sample Logs

The sample application provides several endpoints to generate different types of logs:

1. **Visit the FastAPI interface**: <http://localhost:8000>
   - Interactive API documentation available at <http://localhost:8000/docs>

2. **Generate logs manually**:

   ```bash
   # Generate 20 sample log entries
   curl -X POST "http://localhost:8000/generate-logs?count=20"
   
   # Trigger an error for error logging
   curl http://localhost:8000/simulate-error
   
   # Get application metrics
   curl http://localhost:8000/metrics
   ```

3. **Background logs**: The application automatically generates background logs every 30-60 seconds

### Viewing Logs in Kibana

1. **Open Kibana**: Navigate to <http://localhost:5601>

2. **Create an Index Pattern**:
   - Go to **Stack Management** → **Index Patterns**
   - Click **Create index pattern**
   - Enter `logs-*` as the index pattern
   - Select `@timestamp` as the time field
   - Click **Create index pattern**

3. **View Logs**:
   - Go to **Analytics** → **Discover**
   - Select your `logs-*` index pattern
   - You should see logs flowing in real-time

4. **Create Visualizations**:
   - Go to **Analytics** → **Visualize Library**
   - Create charts for log levels, response times, error rates, etc.

5. **Build Dashboards**:
   - Go to **Analytics** → **Dashboard**
   - Combine multiple visualizations into comprehensive dashboards

### Verifying Log Flow

1. **Check Elasticsearch directly**:

   ```bash
   # List all indices
   curl http://localhost:9200/_cat/indices?v
   
   # Get index stats
   curl http://localhost:9200/logs-*/_stats?pretty
   
   # Search recent logs
   curl "http://localhost:9200/logs-*/_search?pretty&q=*&size=10&sort=@timestamp:desc"
   ```

2. **Monitor Logstash processing**:

   ```bash
   # View Logstash logs
   docker-compose logs logstash
   
   # Check Logstash node stats
   curl http://localhost:9600/_node/stats?pretty
   ```

3. **Application logs**:

   ```bash
   # View application logs
   docker-compose logs app
   ```

## ⚙️ Configuration Details

### Logstash Configuration (`logstash.conf`)

The Logstash configuration includes:

- **TCP Input** (port 5044): Receives JSON-formatted logs from applications
- **UDP Input** (port 5514): Receives syslog-formatted logs
- **JSON Filter**: Parses JSON logs and adds metadata
- **Grok Filter**: Parses syslog messages using regex patterns
- **Elasticsearch Output**: Sends processed logs to Elasticsearch with daily index rotation

### Docker Compose Configuration

Key configuration highlights:

- **Elasticsearch**: Single-node cluster with security disabled for development
- **Logstash**: Custom configuration with health checks and proper dependencies
- **Kibana**: Connected to Elasticsearch with security disabled
- **Application**: Python FastAPI app with structured logging
- **Networks**: Isolated network for service communication
- **Volumes**: Persistent storage for Elasticsearch data

## Sample Log Structure

The application generates structured logs in JSON format:

```json
{
  "@timestamp": "2024-01-15T10:30:45.123Z",
  "level": "INFO",
  "message": "User action performed",
  "service": "demo-app",
  "log_type": "user_action",
  "user_id": "user_42",
  "action": "login",
  "ip_address": "192.168.1.100",
  "session_id": "sess_12345",
  "response_time_ms": 245
}
```

## 🐞 Troubleshooting

### Common Issues

1. **Services not starting**:

   ```bash
   # Check system resources
   docker system df
   docker system prune  # Clean up if needed
   
   # Restart services
   docker-compose down
   docker-compose up -d
   ```

2. **Elasticsearch memory issues**:
   - Ensure at least 4GB RAM is available
   - Reduce ES_JAVA_OPTS in docker-compose.yml if needed

3. **Logs not appearing in Kibana**:
   - Verify index pattern is correct (`logs-*`)
   - Check time range in Kibana (set to "Last 24 hours")
   - Verify application is sending logs: `docker-compose logs app`

4. **Connection issues**:

   ```bash
   # Test Elasticsearch
   curl http://localhost:9200/_cluster/health
   
   # Test Logstash
   curl http://localhost:9600/_node/stats
   
   # Test application
   curl http://localhost:8000/health
   ```

### Logs and Debugging

View all service logs.

```bash
docker-compose logs
```

View specific service logs.

```bash
docker-compose logs elasticsearch
docker-compose logs logstash
docker-compose logs kibana
docker-compose logs app
```

Follow logs in real-time.

```bash
docker-compose logs -f app
```

## 🚀 Extending to Production

For production deployment, consider these enhancements:

### Security

- **Enable Elasticsearch security**: Configure authentication and TLS
- **Secure Logstash**: Add input authentication and SSL/TLS
- **Kibana security**: Enable user authentication and role-based access
- **Network security**: Use private networks and firewalls

### Scalability

- **Elasticsearch cluster**: Deploy multiple nodes for high availability
- **Logstash scaling**: Run multiple Logstash instances with load balancing
- **Resource allocation**: Increase memory and CPU based on log volume

### Monitoring and Alerting

- **Elasticsearch monitoring**: Enable X-Pack monitoring
- **Log-based alerts**: Configure Watcher for critical log events
- **Infrastructure monitoring**: Add Metricbeat for system metrics
- **Uptime monitoring**: Add Heartbeat for service availability

### Data Management

- **Index lifecycle policies**: Implement hot-warm-cold architecture
- **Data retention**: Configure automatic index deletion
- **Backup and restore**: Implement snapshot repositories
- **Index templates**: Define consistent field mappings

### Performance Optimization

- **Index sharding**: Optimize based on data volume and query patterns
- **Logstash tuning**: Adjust pipeline workers and batch sizes
- **Caching**: Implement query result caching in Elasticsearch
- **Data preprocessing**: Filter unnecessary fields at collection time

### Sample Production Configuration

```yaml
# Example production-ready environment variables
environment:
  - xpack.security.enabled=true
  - xpack.security.transport.ssl.enabled=true
  - xpack.security.http.ssl.enabled=true
  - xpack.monitoring.enabled=true
  - cluster.name=production-elk
  - node.name=elk-node-01
  - discovery.seed_hosts=["elk-node-02:9300","elk-node-03:9300"]
  - cluster.initial_master_nodes=["elk-node-01","elk-node-02","elk-node-03"]
```

## 🧹 Cleanup

To stop and remove all services:

Stop services.

```bash
docker-compose down
```

Remove all data (including Elasticsearch indices).

```bash
docker-compose down -v
```

Remove images (optional).

```bash
docker-compose down --rmi all
```

## 📚 Resources and Documentation

- [Elasticsearch Documentation](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html)
- [Logstash Documentation](https://www.elastic.co/guide/en/logstash/current/index.html)
- [Kibana Documentation](https://www.elastic.co/guide/en/kibana/current/index.html)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

## 🆘 Support

For issues with this prototype:

1. Check the troubleshooting section above
2. Review service logs: `docker-compose logs <service-name>`
3. Verify system resources and requirements
4. Check official ELK stack documentation for specific issues

## ⚖️ License

This project is licensed under the [MIT License](LICENSE).

Enjoy! 🎉
