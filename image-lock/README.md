# Summary

This is a flag demonstrating an adversarial attack against a machine learning platform. A face model is used to compare a supplied webcam image against a target image.

The flag will be provided only when the embedding resulting from the image is sufficiently similar to the expected face embedding.

Note this challenge was provided to Hamilton, but I don't believe they ever ran it after I warned them about resource requirements.

# Configuration

Most of the configuration lives in `docker-compose.yml`. In particular, the flag can be changed by setting an environment variable in here.

# Deployment

This flag is designed to be deployed on Docker. It can function on a local Docker Compose deployment, or be deployed to a Docker Swarm cluster (multiple replicas).

The service exposes ports 80 and 8000, with 8000 being the API backend. The JavaScript on the page expects to find this API on port 8000 of the same domain, so don't change it! The web site can be moved to a different port than 80 if required.

Note that the API service may consume significant CPU per request. Every single request will use multiple CPU cores. The service will balk at more than 15 concurrent requests per instance, throwing a 503, to prevent it from getting utterly snowed under. Hopefully that ensures bad solutions break, and it recovers and survives (fingers crossed).

## Single host deployment

On a single host, a single copy of the services can be build and deployed locally.

`docker compose build`

`docker compose up`

Note that the ports will be exposed on all IPv4 addresses. Firewalls may need to be configured to permit access to ports 80 and 8000.

## Deployment to Swarm

Since the API may require multiple hosts, this has been developed to be possible (but not mandatory) to deploy as a cluster on Docker swarm mode.

Docker swarm mode can be started by executing `docker swarm init` on a dedicated Docker node, then having other nodes join using the provided command.

If deploying to Docker Swarm, you must have access to a private Docker Registry. This could be locally hosted, or a cloud one (e.g. Google Artifact Registry, which only charges for storage). This is required for Swarm operation.

Log in to the private registry, and ensure it is configured to be used for images with a particular prefix.

In the `docker-compose.yml` file, alter each entry's "image" to a registry path. Build the images with `docker compose build`, and push them to the registry with `docker compose push`.

Set the number of replica services on the "api" service in `docker-compose.yml`. The number of nodes would be appropriate, as even a single instance can use all CPUs.

## Deployment with GPU

Warning: I haven't tested deployment of this challenge with a GPU. The requests aren't batched in a way optimal for GPUs anyway.

It should in theory be possible by completing the Nvidia set-up steps at https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html for Docker, uncommenting the lines which attache the GPU in the compose file, and changing the "device" environment variable to "cuda".

It's probably not worth the time, compared to deploying on multiple CPU hosts.
