# AI Jail - Docker Setup Guide

## Prerequisites
You need to install Docker on your system. Follow these steps:

### For Ubuntu/Debian:
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add your user to docker group (optional, for non-root access)
sudo usermod -aG docker $USER
newgrp docker
```

### For other Linux distributions:
Visit: https://docs.docker.com/engine/install/

## Building and Running the Container

Once Docker is installed, run these commands:

```bash
# Build the image
docker compose build

# Start the container in the background
docker compose up -d

# View logs
docker compose logs -f ai-jail

# Stop the container
docker compose down
```

## Security Features Enabled

✅ **Network Isolation**: Container has its own network bridge
✅ **Filesystem Isolation**: Read-only filesystem with only specific mount points
✅ **Dropped Capabilities**: Most Linux capabilities removed
✅ **Resource Limits**: CPU capped at 2 cores, Memory at 1GB max
✅ **No TTY Access**: Prevents interactive shell access
✅ **No stdin**: Prevents input from outside

## Directory Structure

- `/app-data/` - Isolated data directory (mounted in container)
- `/app-output/` - Isolated output directory (mounted in container)
- Everything else is restricted and read-only

The container can ONLY read/write to the directories you explicitly mount.
It cannot access your personal files, system directories, or anything outside
the container's `/app` directory.

## Next Steps

1. Install Docker
2. Run `docker compose build`
3. Run `docker compose up -d`
4. Check logs with `docker compose logs -f ai-jail`
