# Copyright 2016 The Kubernetes Authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# Build the swift-poc-dev-repository example

# Usage:
#   [VERSION=v3] [REGISTRY="staging-k8s.gcr.io"] make build
VERSION?=v5
REGISTRY?=351334432989.dkr.ecr.eu-central-1.amazonaws.com

# Updated release to build both architectures
release: clean build-all push-all clean

# Build for both architectures
build-all: build-x86 build-arm

# Push both architectures
push-all: push-x86 push-arm

# Build for x86 architecture
build-x86:
	docker buildx build --load --platform linux/amd64 -t ${REGISTRY}/swift-poc-dev-repository:${VERSION}-x86 .

# Build for ARM architecture
build-arm:
	docker buildx build --load --platform linux/arm64 -t ${REGISTRY}/swift-poc-dev-repository:${VERSION}-arm .

# Push x86 image
push-x86:
	docker buildx build --push --platform linux/amd64 -t ${REGISTRY}/swift-poc-dev-repository:${VERSION}-x86 .

# Push ARM image
push-arm:
	docker buildx build --push --platform linux/arm64 -t ${REGISTRY}/swift-poc-dev-repository:${VERSION}-arm .

# Build multi-architecture manifest
build-manifest:
	docker manifest create ${REGISTRY}/swift-poc-dev-repository:${VERSION} \
		${REGISTRY}/swift-poc-dev-repository:${VERSION}-x86 \
		${REGISTRY}/swift-poc-dev-repository:${VERSION}-arm
	docker manifest push ${REGISTRY}/swift-poc-dev-repository:${VERSION}

# Build for native architecture (ARM on ARM machines, x86 on x86 machines)
build:
	docker buildx build --load -t ${REGISTRY}/swift-poc-dev-repository:${VERSION} .

# Push for native architecture
push:
	docker buildx build --push -t ${REGISTRY}/swift-poc-dev-repository:${VERSION} .

# Build for current architecture only (useful for ARM machines)
build-native:
	docker build -t ${REGISTRY}/swift-poc-dev-repository:${VERSION}-native .

# Remove previous images and containers
clean:
	docker rm -f swift-poc-dev-repository:${VERSION} 2> /dev/null || true
	docker rm -f swift-poc-dev-repository:${VERSION}-x86 2> /dev/null || true
	docker rm -f swift-poc-dev-repository:${VERSION}-arm 2> /dev/null || true
	docker rm -f swift-poc-dev-repository:${VERSION}-native 2> /dev/null || true

.PHONY: release clean build push build-all push-all build-x86 build-arm push-x86 push-arm build-manifest build-native
