#!/usr/bin/env zsh
# 2025-07-09 CM
# Commands to build a Docker image for ECR and push it

# First, manually login Docker into the ECR
# e.g.
aws ecr get-login-password --region us-east-1  --profile PowerUserAccess-675772066871 | docker login --username AWS --password-stdin 675772066871.dkr.ecr.us-east-1.amazonaws.com

# ECR requires linux/amd64 whereas the MacBook Pro M4 defaults to linux/arm64
docker build --platform linux/amd64  -t 675772066871.dkr.ecr.us-east-1.amazonaws.com/ia2-mcp:latest .
docker push 675772066871.dkr.ecr.us-east-1.amazonaws.com/ia2-mcp:latest