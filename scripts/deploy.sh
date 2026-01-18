#!/bin/bash

# Udatracker deployment script
# Usage: ./scripts/deploy.sh [environment]

set -e  # Exit on error

ENVIRONMENT=${1:-staging}
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
VERSION=$(git describe --tags --always --dirty)

echo "🚀 Deploying Udatracker v$VERSION to $ENVIRONMENT"

# Validate environment
case $ENVIRONMENT in
    staging|production)
        echo "Deploying to $ENVIRONMENT"
        ;;
    *)
        echo "Error: Unknown environment '$ENVIRONMENT'"
        echo "Usage: $0 [staging|production]"
        exit 1
        ;;
esac

# Load environment-specific variables
if [ -f ".env.$ENVIRONMENT" ]; then
    echo "Loading environment variables from .env.$ENVIRONMENT"
    set -a  # Automatically export all variables
    source ".env.$ENVIRONMENT"
    set +a
fi

# Run pre-flight checklist
echo "Running pre-flight checklist..."
./scripts/preflight_checklist.sh

# Build Docker image
echo "Building Docker image..."
DOCKER_IMAGE="udatracker:$ENVIRONMENT-$VERSION"
docker build -t $DOCKER_IMAGE -f docker/Dockerfile .

# Run tests in container (optional)
echo "Running containerized tests..."
docker run --rm $DOCKER_IMAGE pytest tests/unit/ -v --tb=short

# Tag for registry (if using container registry)
if [ -n "$DOCKER_REGISTRY" ]; then
    REGISTRY_IMAGE="$DOCKER_REGISTRY/udatracker:$ENVIRONMENT-$VERSION"
    docker tag $DOCKER_IMAGE $REGISTRY_IMAGE
    echo "Pushing to registry..."
    docker push $REGISTRY_IMAGE
fi

# Deploy based on environment
case $ENVIRONMENT in
    staging)
        echo "Deploying to staging..."

        # Stop existing containers
        docker-compose -f docker-compose.staging.yml down || true

        # Start new deployment
        DOCKER_IMAGE=$DOCKER_IMAGE docker-compose -f docker-compose.staging.yml up -d

        # Wait for health check
        echo "Waiting for service to be healthy..."
        for i in {1..30}; do
            if curl -f http://localhost:5001/health > /dev/null 2>&1; then
                echo "Service is healthy!"
                break
            fi
            if [ $i -eq 30 ]; then
                echo "Service failed to become healthy"
                exit 1
            fi
            sleep 2
        done

        # Run smoke tests
        echo "Running smoke tests..."
        UDATRACKER_URL=http://localhost:5001 pytest tests/e2e/test_smoke.py::TestProductionSmoke -v

        echo "✅ Staging deployment complete!"
        ;;

    production)
        echo "Deploying to production..."

        # Production deployment would use your orchestration tool
        # For example, Kubernetes:
        # kubectl set image deployment/udatracker udatracker=$DOCKER_IMAGE

        # Or Docker Swarm:
        # docker service update --image $DOCKER_IMAGE udatracker

        # For this example, we'll use docker-compose with zero-downtime
        echo "Performing zero-downtime deployment..."

        # Start new container
        docker-compose -f docker-compose.prod.yml up -d --scale udatracker=2 --no-recreate

        # Wait for new containers to be healthy
        echo "Waiting for new containers to be healthy..."
        sleep 10

        # Stop old containers
        docker-compose -f docker-compose.prod.yml up -d --scale udatracker=2

        echo "✅ Production deployment complete!"
        ;;
esac

# Clean up old images (keep last 5)
echo "Cleaning up old images..."
docker images "udatracker:$ENVIRONMENT-*" --format "{{.ID}} {{.Tag}}" | \
    sort -r -k2 | \
    tail -n +6 | \
    cut -d' ' -f1 | \
    xargs -r docker rmi || true

echo "🎉 Deployment completed successfully!"
echo "Version: $VERSION"
echo "Environment: $ENVIRONMENT"
echo "Timestamp: $TIMESTAMP"
