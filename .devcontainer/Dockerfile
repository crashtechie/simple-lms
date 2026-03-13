# Simple LMS Development Container
# Based on Microsoft's Python devcontainer with Node.js

FROM mcr.microsoft.com/devcontainers/python:1-3.11-bullseye

# Avoid warnings by switching to noninteractive
ENV DEBIAN_FRONTEND=noninteractive

# Remove Yarn repository if it exists (we'll install via npm instead)
RUN rm -f /etc/apt/sources.list.d/yarn.list

# Configure apt and install packages
RUN apt-get update \
    && apt-get -y install --no-install-recommends \
    # Common utilities
    curl \
    wget \
    git \
    vim \
    nano \
    less \
    jq \
    unzip \
    zip \
    ca-certificates \
    gnupg \
    lsb-release \
    # Build essentials
    build-essential \
    gcc \
    g++ \
    make \
    # PostgreSQL client
    postgresql-client \
    libpq-dev \
    # Python development
    python3-dev \
    python3-pip \
    python3-venv \
    # Security tools
    openssl \
    # Network tools
    net-tools \
    iputils-ping \
    dnsutils \
    # Process management
    htop \
    procps \
    # Clean up
    && apt-get autoremove -y \
    && apt-get clean -y \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js 20.x LTS
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean -y \
    && rm -rf /var/lib/apt/lists/*

# Install global Node packages (one at a time for better error handling)
##RUN npm install -g yarn && \
##    npm install -g typescript && \
##    npm install -g eslint && \
##    npm install -g prettier && \
##    npm install -g @commitlint/cli && \
##    npm install -g @commitlint/config-conventional

# Install Python development tools
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Install Python code quality tools
RUN pip install --no-cache-dir \
    black \
    isort \
    flake8 \
    pylint \
    mypy \
    bandit \
    safety

# Install Python testing tools
RUN pip install --no-cache-dir \
    pytest \
    pytest-django \
    pytest-cov \
    pytest-xdist \
    pytest-mock \
    factory-boy \
    faker \
    coverage

# Install Python Django tools
RUN pip install --no-cache-dir \
    django-debug-toolbar \
    django-extensions \
    ipython \
    ipdb

# Install Python security tools
RUN pip install --no-cache-dir \
    cryptography

# Install HTTPie for API testing
RUN pip install --no-cache-dir httpie

# Create workspace directory
RUN mkdir -p /workspace

# Set up bash history persistence
RUN SNIPPET="export PROMPT_COMMAND='history -a' && export HISTFILE=/commandhistory/.bash_history" \
    && mkdir -p /commandhistory \
    && touch /commandhistory/.bash_history \
    && chown -R vscode:vscode /commandhistory \
    && echo "$SNIPPET" >> "/home/vscode/.bashrc"

# Set up git configuration
RUN git config --system core.editor "vim" \
    && git config --system init.defaultBranch "main" \
    && git config --system pull.rebase false

# Create useful aliases
RUN echo 'alias ll="ls -lah"' >> /home/vscode/.bashrc \
    && echo 'alias python=python3' >> /home/vscode/.bashrc \
    && echo 'alias pip=pip3' >> /home/vscode/.bashrc \
    && echo 'alias dc="docker-compose"' >> /home/vscode/.bashrc \
    && echo 'alias dcu="docker-compose up"' >> /home/vscode/.bashrc \
    && echo 'alias dcd="docker-compose down"' >> /home/vscode/.bashrc \
    && echo 'alias dcr="docker-compose restart"' >> /home/vscode/.bashrc \
    && echo 'alias dps="docker ps"' >> /home/vscode/.bashrc \
    && echo 'alias manage="python application/backend/manage.py"' >> /home/vscode/.bashrc \
    && echo 'alias test-backend="pytest application/backend/tests"' >> /home/vscode/.bashrc \
    && echo 'alias test-frontend="cd application/frontend && npm test"' >> /home/vscode/.bashrc \
    && echo 'alias lint-python="black . && isort . && flake8 . && pylint application/backend/"' >> /home/vscode/.bashrc \
    && echo 'alias lint-js="cd application/frontend && npm run lint"' >> /home/vscode/.bashrc \
    && echo 'alias security-check="bandit -r application/backend/ && safety check"' >> /home/vscode/.bashrc

# Set up Python virtual environment location
ENV VIRTUAL_ENV=/workspace/.venv
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

# Switch back to dialog for any ad-hoc use of apt-get
ENV DEBIAN_FRONTEND=dialog

# Set working directory
WORKDIR /workspace

# Switch to vscode user
USER vscode

# Display versions
RUN echo "=== Development Container Versions ===" \
    && python --version \
    && node --version \
    && npm --version \
    && yarn --version \
    && git --version \
    && psql --version \
    && echo "======================================"
