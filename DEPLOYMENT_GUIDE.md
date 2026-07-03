# Dashboard Deployment & Operations Guide

Production deployment and management for RAG Evaluation Dashboard.

## Deployment Options

### Option 1: Streamlit Cloud (Easiest)

**Prerequisites:**
- GitHub account
- GitHub repository with dashboard code
- Streamlit account

**Steps:**

1. **Push code to GitHub:**
```bash
git add dashboard.py app/dashboard/ generate_dashboard_data.py
git commit -m "Add evaluation dashboard"
git push origin main
```

2. **Deploy on Streamlit Cloud:**
   - Go to https://share.streamlit.io
   - Click "New app"
   - Select your GitHub repo and `dashboard.py`
   - Click "Deploy"

3. **Access dashboard:**
   - URL: `https://<username>-<repo>-<random>.streamlit.app`
   - Runs in Streamlit-hosted environment
   - Auto-updates on Git push

**Pros:**
- Simple deployment (1 click)
- Free tier available
- Auto SSL/HTTPS
- Handles scaling
- Easy sharing

**Cons:**
- Limited to Streamlit infrastructure
- Cold start delays
- Resource limitations
- Dependent on Streamlit availability

---

### Option 2: Docker Container

**Prerequisites:**
- Docker installed
- Docker Hub account (for image registry)

**Create Dockerfile:**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY dashboard.py .
COPY app/ app/
COPY generate_dashboard_data.py .
COPY data/ data/ 2>/dev/null || true

# Create evaluation data directory
RUN mkdir -p data/evaluations

# Expose port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Run dashboard
CMD ["streamlit", "run", "dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

**Create requirements-docker.txt:**
```
streamlit==1.28.1
plotly==5.17.0
pandas==2.0.3
numpy==1.24.3
uvicorn==0.23.2
fastapi==0.104.1
pydantic==2.5.0
```

**Build and run:**

```bash
# Build image
docker build -t rag-dashboard:latest .

# Run container
docker run \
  -p 8501:8501 \
  -v $(pwd)/data/evaluations:/app/data/evaluations \
  rag-dashboard:latest

# Or with docker-compose
docker-compose up -d
```

**Docker Compose (docker-compose.yml):**

```yaml
version: '3.8'

services:
  dashboard:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./data/evaluations:/app/data/evaluations
      - ./data/chroma:/app/data/chroma
    environment:
      - STREAMLIT_SERVER_PORT=8501
      - STREAMLIT_SERVER_ADDRESS=0.0.0.0
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

**Pros:**
- Full control
- Portable across environments
- Can push to Docker Hub/ECR
- Easy scaling
- Predictable environment

**Cons:**
- More setup required
- Need Docker knowledge
- Resource management needed
- Registry costs for private images

---

### Option 3: Kubernetes (Production Scale)

**Create deployment manifest (dashboard-deployment.yaml):**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rag-dashboard
  labels:
    app: rag-dashboard
spec:
  replicas: 2
  selector:
    matchLabels:
      app: rag-dashboard
  template:
    metadata:
      labels:
        app: rag-dashboard
    spec:
      containers:
      - name: dashboard
        image: your-registry/rag-dashboard:latest
        ports:
        - containerPort: 8501
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 5
          periodSeconds: 5
        volumeMounts:
        - name: evaluations
          mountPath: /app/data/evaluations
      volumes:
      - name: evaluations
        persistentVolumeClaim:
          claimName: dashboard-pvc

---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: dashboard-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi

---
apiVersion: v1
kind: Service
metadata:
  name: rag-dashboard
spec:
  type: LoadBalancer
  ports:
  - port: 80
    targetPort: 8501
  selector:
    app: rag-dashboard

---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: rag-dashboard-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: rag-dashboard
  minReplicas: 2
  maxReplicas: 5
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 80
```

**Deploy:**

```bash
# Apply manifests
kubectl apply -f dashboard-deployment.yaml

# Check status
kubectl get pods
kubectl logs -f deployment/rag-dashboard

# Port forward for local access
kubectl port-forward svc/rag-dashboard 8501:80
```

**Pros:**
- Enterprise-grade orchestration
- Auto-scaling
- Self-healing
- Rolling updates
- Multi-region deployment

**Cons:**
- Complex setup
- Requires K8s knowledge
- Overkill for small deployments
- Higher operational cost

---

### Option 4: Self-Hosted with Nginx

**Setup Nginx reverse proxy:**

```nginx
# /etc/nginx/sites-available/rag-dashboard
upstream streamlit {
    server 127.0.0.1:8501;
}

server {
    listen 80;
    listen [::]:80;
    server_name dashboard.example.com;

    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name dashboard.example.com;

    # SSL certificates (Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/dashboard.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/dashboard.example.com/privkey.pem;

    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript;
    gzip_min_length 1000;

    # Logging
    access_log /var/log/nginx/dashboard_access.log;
    error_log /var/log/nginx/dashboard_error.log;

    location / {
        proxy_pass http://streamlit;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 86400;
        proxy_buffering off;
    }

    location /_stcore/stream {
        proxy_pass http://streamlit/_stcore/stream;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "Upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;
        proxy_request_buffering off;
    }
}
```

**Enable and restart Nginx:**

```bash
sudo ln -s /etc/nginx/sites-available/rag-dashboard /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

**Setup systemd service for dashboard:**

```ini
# /etc/systemd/system/rag-dashboard.service
[Unit]
Description=RAG Evaluation Dashboard
After=network.target

[Service]
Type=simple
User=dashboard
WorkingDirectory=/home/dashboard/rag-project
ExecStart=/usr/bin/streamlit run dashboard.py --server.port 8501
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

**Start service:**

```bash
sudo systemctl enable rag-dashboard
sudo systemctl start rag-dashboard
sudo systemctl status rag-dashboard
```

**Setup SSL with Let's Encrypt:**

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --nginx -d dashboard.example.com

# Auto-renewal
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

**Pros:**
- Full control
- Low cost
- Can customize everything
- Good for small/medium scale

**Cons:**
- Requires Linux knowledge
- Manual scaling
- Manual SSL/HTTPS
- Maintenance overhead

---

## Monitoring & Operations

### System Monitoring

**Install Prometheus + Grafana:**

```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'streamlit'
    static_configs:
      - targets: ['localhost:8501']
```

**Key metrics to monitor:**
- HTTP request latency
- Error rate
- Memory usage
- CPU usage
- Data load time
- Chart render time

### Application Logging

**Configure logging:**

```python
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('dashboard.log')
    ]
)

logger = logging.getLogger(__name__)
```

**Log aggregation:**
- ELK Stack (Elasticsearch, Logstash, Kibana)
- Datadog
- Splunk
- CloudWatch (AWS)

### Alerting

**Setup alerts for:**
- High latency (> 2s)
- Memory usage (> 80%)
- Error rate (> 5%)
- Data staleness (> 1 hour old)
- Dashboard unreachable

### Backup & Recovery

**Backup evaluation data:**

```bash
# Daily backup
0 2 * * * tar -czf /backups/evaluations_$(date +\%Y\%m\%d).tar.gz /app/data/evaluations/

# Store in S3
aws s3 cp /backups/evaluations_*.tar.gz s3://my-backups/dashboard/
```

---

## Performance Optimization

### Caching Strategy

**Add Streamlit caching:**

```python
@st.cache_data(ttl=3600)
def load_evaluations():
    return loader.load_all_evaluations()

@st.cache_resource
def get_calculator():
    return DashboardMetricsCalculator()
```

### Database Backend

**Migrate to database for large scale:**

```python
# Instead of JSON files
def load_evaluations_from_db(limit=100):
    query = """
    SELECT * FROM evaluations 
    ORDER BY evaluated_at DESC 
    LIMIT %s
    """
    return db.fetch(query, (limit,))
```

### CDN for Static Assets

**Serve dashboard from CDN:**
- CloudFlare
- AWS CloudFront
- Google Cloud CDN

---

## Troubleshooting

### Dashboard not responding

```bash
# Check service status
systemctl status rag-dashboard

# Check logs
journalctl -u rag-dashboard -f

# Restart service
systemctl restart rag-dashboard
```

### High memory usage

```bash
# Check memory
ps aux | grep streamlit

# Reduce cache size in dashboard.py
# Limit displayed evaluations
# Clear old evaluation files
```

### Slow data loading

```bash
# Optimize data loading
# Use database instead of files
# Implement pagination
# Add caching layer
```

---

## Cost Analysis

| Option | Setup | Monthly | Scaling |
|--------|-------|---------|---------|
| Streamlit Cloud | Minimal | Free-$100 | Auto |
| Docker (self-hosted) | Low | $5-50 | Manual |
| Kubernetes | High | $50-500 | Auto |
| Nginx (self-hosted) | Low | $5-20 | Manual |

---

## Production Checklist

- [ ] SSL/HTTPS enabled
- [ ] Authentication configured
- [ ] Database backup plan
- [ ] Monitoring setup
- [ ] Alert configuration
- [ ] Log aggregation
- [ ] Disaster recovery plan
- [ ] Load testing completed
- [ ] Security audit passed
- [ ] Documentation updated
- [ ] Team training completed
- [ ] SLA defined

---

## Next Steps

1. Choose deployment option based on scale
2. Follow setup for selected option
3. Test in staging environment
4. Configure monitoring and alerts
5. Plan for maintenance and updates
6. Document runbooks for team
7. Schedule team training
8. Deploy to production
9. Monitor for 48 hours
10. Optimize based on metrics
