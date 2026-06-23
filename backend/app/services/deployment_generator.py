import re
from dataclasses import dataclass


@dataclass(frozen=True)
class DeploymentSpec:
    application_name: str
    docker_image: str
    cpu: str = "250m"
    memory: str = "256Mi"
    replicas: int = 2
    port: int = 8080
    environment: str = "dev"


def normalize_name(value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9-]", "-", value.lower()).strip("-")
    cleaned = re.sub(r"-+", "-", cleaned)
    if not cleaned:
        raise ValueError("Name must contain at least one letter or number")
    return cleaned[:63].strip("-")


def generate_kubernetes_manifest(spec: DeploymentSpec) -> str:
    name = normalize_name(spec.application_name)
    namespace = f"{name}-{normalize_name(spec.environment)}"

    return f"""apiVersion: v1
kind: Namespace
metadata:
  name: {namespace}
  labels:
    automadev.io/project: {name}
    automadev.io/environment: {normalize_name(spec.environment)}
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {name}
  namespace: {namespace}
  labels:
    app.kubernetes.io/name: {name}
    app.kubernetes.io/managed-by: automadev
spec:
  replicas: {spec.replicas}
  selector:
    matchLabels:
      app.kubernetes.io/name: {name}
  template:
    metadata:
      labels:
        app.kubernetes.io/name: {name}
        app.kubernetes.io/managed-by: automadev
    spec:
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: app
          image: {spec.docker_image}
          imagePullPolicy: IfNotPresent
          ports:
            - name: http
              containerPort: {spec.port}
          resources:
            requests:
              cpu: {spec.cpu}
              memory: {spec.memory}
            limits:
              cpu: {spec.cpu}
              memory: {spec.memory}
          readinessProbe:
            httpGet:
              path: /readyz
              port: http
            periodSeconds: 10
          livenessProbe:
            httpGet:
              path: /healthz
              port: http
            periodSeconds: 20
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop:
                - ALL
---
apiVersion: v1
kind: Service
metadata:
  name: {name}
  namespace: {namespace}
spec:
  selector:
    app.kubernetes.io/name: {name}
  ports:
    - name: http
      port: 80
      targetPort: http
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: {name}
  namespace: {namespace}
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: {name}
  minReplicas: {spec.replicas}
  maxReplicas: {max(spec.replicas * 3, spec.replicas + 1)}
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
"""
