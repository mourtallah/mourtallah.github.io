---
title: "Core Kubernetes"
author: "Jay Vyas and Chris Love"
summary: "Deep-dive engineering notes covering containers, continuous reconciliation, pods, infrastructure drift, and declarative YAML configurations."
cover: "/images/library/core-kubernetes-cover.jpg"
date: 2024-11-15
status: "reading"
totalChapters: 15
chapters:
  - number: "01"
    title: "Why Kubernetes exists"
    anchor: "chapter-1"
    published: true
  - number: "02"
    title: "Why the Pod?"
    published: false
  - number: "03"
    title: "Let's build a Pod"
    published: false
  - number: "04"
    title: "Using cgroups for processes in our Pods"
    published: false
  - number: "05"
    title: "CNIs and providing the Pod with a network"
    published: false
  - number: "06"
    title: "Troubleshooting large-scale network errors"
    published: false
  - number: "07"
    title: "Pod storage and the CSI"
    published: false
  - number: "08"
    title: "Storage implementation and modeling"
    published: false
  - number: "09"
    title: "Running Pods: How the kubelet works"
    published: false
  - number: "10"
    title: "DNS in Kubernetes"
    published: false
  - number: "11"
    title: "The core of the control plane"
    published: false
  - number: "12"
    title: "etcd and the control plane"
    published: false
  - number: "13"
    title: "Container and Pod security"
    published: false
  - number: "14"
    title: "Nodes and Kubernetes security"
    published: false
  - number: "15"
    title: "Installing applications"
    published: false
---

<figure class="book-cover">
  <img src="/images/library/core-kubernetes-cover.jpg" alt="Core Kubernetes book cover" />
</figure>

## Chapter Notes

<details id="chapter-1" open>
<summary>Chapter 1: Why Kubernetes, Key Terms &amp; Core Foundations (Part 1)</summary>

Kubernetes (K8s) is an open-source platform designed to automate the deployment, scaling, and management of containerized applications. It provides an API to manage cloud resources such as storage, networking, and security for containers and so much more.

### Why Use Kubernetes?

In modern DevOps practices, *automation* of cloud infrastructure is crucial. Kubernetes facilitates seamless and reproducible management of these environments, enhancing efficiency and reliability and most of all, ease.

### Key Terms in Kubernetes

- **Cluster API**: A toolset for managing the Kubernetes clusters and their configurations.
- **Continuous Reconciliation**: The process by which Kubernetes continuously ensures that the actual state of the system matches the desired state defined by the user, usually in a YAML file, or collection of YAML files.
- **Privileged Containers**: Containers that operate in the kernel with elevated permissions, allowing them to perform actions typically restricted, such as modifying system settings or accessing hardware devices.
- **CNI and CSI**: Container Network Interface (CNI) and Container Storage Interface (CSI) are standard specifications for containers that enable pluggable networking and storage solution integrations for Kubernetes pods.
- **Container**: A lightweight, standalone executable package that includes everything needed to run its software, including code, runtime, system tools, dependencies and libraries.
- **Control Plane**: The set of components that manage the overall state of the Kubernetes cluster, including scheduling and managing workloads.
- **DaemonSet**: A component that ensures that a copy of a pod runs on all (or a subset of) nodes in the cluster.
- **Deployment**: An API object that manages a replicated application, providing declarative updates to pods and replica sets.
- **kubectl**: The command-line tool for interacting with the Kubernetes API server.
- **kubelet**: An agent that runs on each node in the cluster, ensuring that containers are running in pods as expected.
- **Node**: A worker machine in Kubernetes, which can be a virtual or physical machine, running the necessary services to support pods.
- **OCI**: Open Container Initiative, which defines standards for container formats and runtimes.
- **Pod**: The smallest deployable unit in Kubernetes, representing a single instance of a running process in a cluster.

### Addressing Infrastructure Drift with Kubernetes

Over time, the configuration of applications and their associated resources can drift from the original design due to updates, migrations, and undocumented changes. Kubernetes centralizes the management of application states, mitigating issues such as:

- Updating parts of the application.
- Updating versions of application components.
- Restricting application access.
- Migrating from outdated hardware or software.
- Load balancing application traffic.
- Documenting infrastructure changes.

By maintaining a desired state configuration, Kubernetes ensures consistency and eliminates configuration drift: the definition of the environment is declared in a file, and Kubernetes handles updating the state of the environment to match that definition.

### Evolution from Previous Technologies

Prior to Kubernetes, tools like Puppet, Chef, Mesos, Ansible, and SaltStack were used to manage complex application states. Kubernetes integrates the best features of these technologies into a unified framework, streamlining container orchestration and management.

### The Role of Containerization and the "It WoRkS oN mY MaChInE" Problem

Containers package applications with their dependencies, ensuring consistency across different environments. This approach resolves issues related to dependency management and environment discrepancies. By combining containers with Kubernetes, we can achieve scalable, immutable, and portable application deployments that are easy to set up, and resilient to all kinds of effects that would be a pain to fix and maintain otherwise.

### Core Foundations of Kubernetes

Kubernetes operates on declarative configurations defined in YAML or JSON files, encompassing many different resources and components, including:

- Server configurations (ports, IP routes).
- Persistent storage for applications.
- Application hosting specifications.
- Security settings (RBAC, networking rules).
- DNS configurations.

These configurations represent objects within the Kubernetes API, allowing the system to monitor and reconcile the actual state with the desired state, often automatically addressing discrepancies without manual intervention.

### Sample Application Deployment

The following code snippet is a Dockerfile that builds an image capable of running MySQL.

*MySQL Server:*

```dockerfile
FROM alpine:3.15.4
RUN apk add --no-cache mysql
ENTRYPOINT ["/usr/bin/mysqld"]
```

Typically we'd build the image and push it to some kind of OCI or artifact registry such as **Harbor** or, more probably, **DockerHub**.

We might also want to build a container to talk to this service (maybe we have a custom Python app that serves as a MySQL client). We might define its Docker image like so:

*Python Client:*

```dockerfile
FROM python:3.7
WORKDIR /myapp
COPY src/requirements.txt ./
RUN pip install -r requirements.txt
COPY src /myapp
CMD ["python", "mysql-custom-client.py"]
```

Now, if we wanted to run our client and the MySQL server as containers in a Kubernetes environment, we could easily do so by creating two Pods in a file (for example, `my-app.yaml`) and executing it with `kubectl`: `kubectl create -f my-app.yaml`

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: core-k8s
spec:
  containers:
    - name: my-mysql-server
      image: myregistry.com/mysql-server:v1.0
```

`kubectl` will connect to the API server and transfer the configuration to it, then K8s automatically compares and reconciles the state of the system with the newly stored configuration.

Some things have to be in place first though:

- It requires that the specified OCI images are present and accessible from the node in the cluster.
- Nodes must be running, and able to respond to the required updates in their Node object via `kubelet`, which communicates with the API server.

</details>
