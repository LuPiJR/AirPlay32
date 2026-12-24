FROM agents-in-the-cloud-workspace

ARG DEBIAN_FRONTEND=noninteractive

# --------------------------------------------------
# KiCad 10 repository
# --------------------------------------------------

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        software-properties-common && \
    add-apt-repository --yes \
        ppa:kicad/kicad-10.0-releases

# --------------------------------------------------
# Fix Ubuntu architecture variant issue
# --------------------------------------------------

RUN set -eux; \
    for file in /etc/apt/sources.list.d/*.sources; do \
        [ -f "$file" ] || continue; \
        if grep -q "kicad-10.0-releases" "$file"; then \
            sed -i '/^Architectures:/d' "$file"; \
            sed -i "/^Types:/a Architectures: $(dpkg --print-architecture)" "$file"; \
        fi; \
    done; \
    apt-get -o Acquire::Retries=3 update; \
    apt-cache policy kicad; \
    candidate="$(apt-cache policy kicad | awk '/Candidate:/ {print $2}')"; \
    case "$candidate" in \
        10.*|*:10.*) echo "KiCad 10 available: $candidate" ;; \
        *) echo "ERROR: KiCad 10 unavailable. Candidate: $candidate"; exit 1 ;; \
    esac

# --------------------------------------------------
# PCB engineering tools
# --------------------------------------------------

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        kicad \
        kicad-symbols \
        kicad-footprints \
        kicad-templates \
        python3-venv \
        poppler-utils \
        librsvg2-bin \
        libcairo2 \
        ngspice \
        openjdk-25-jre \
        xvfb \
        xauth && \
    rm -rf /var/lib/apt/lists/*

# Verify KiCad 10 before installing other tools
RUN kicad-cli version && \
    kicad-cli version | grep -q '^10\.'

# --------------------------------------------------
# KiCad MCP Server
# --------------------------------------------------

RUN git clone --depth 1 --branch v2.10.0 \
    https://github.com/mixelpixx/KiCAD-MCP-Server.git \
    /opt/kicad-mcp

RUN cd /opt/kicad-mcp && \
    npm ci && \
    npm run build && \
    python3 -m venv --system-site-packages .venv && \
    .venv/bin/pip install --no-cache-dir -r requirements.txt

# --------------------------------------------------
# Freerouting automatic PCB router
# --------------------------------------------------

RUN mkdir -p /opt/freerouting && \
    curl -fsSL --retry 3 \
        https://github.com/freerouting/freerouting/releases/download/v2.6.0/freerouting-2.6.0.jar \
        -o /opt/freerouting/freerouting.jar && \
    echo "a2929fe37767a71d119f52ac99a1615a9aa2b0538742fa514ddafd72a7785729  /opt/freerouting/freerouting.jar" \
        | sha256sum -c -

# --------------------------------------------------
# EasyEDA / LCSC component importer
# --------------------------------------------------

RUN python3 -m venv /opt/easyeda2kicad && \
    /opt/easyeda2kicad/bin/pip install \
        --no-cache-dir easyeda2kicad==1.0.1 && \
    ln -s /opt/easyeda2kicad/bin/easyeda2kicad \
        /usr/local/bin/easyeda2kicad

# --------------------------------------------------
# Environment configuration
# --------------------------------------------------

ENV KICAD_PYTHON=/opt/kicad-mcp/.venv/bin/python
ENV KICAD_BACKEND=swig
ENV FREEROUTING_JAR=/opt/freerouting/freerouting.jar
ENV NODE_ENV=production

# --------------------------------------------------
# Final installation verification
# --------------------------------------------------

RUN kicad-cli version && \
    kicad-cli version | grep -q '^10\.' && \
    "$KICAD_PYTHON" -c "import pcbnew; print(pcbnew.GetBuildVersion())" && \
    test -f /usr/share/kicad/template/sym-lib-table && \
    test -f /usr/share/kicad/template/fp-lib-table && \
    test -f /usr/share/kicad/symbols/Device.kicad_sym && \
    test -d /usr/share/kicad/footprints/Resistor_SMD.pretty && \
    java -version && \
    ngspice --version && \
    easyeda2kicad --help && \
    test -f /opt/kicad-mcp/dist/index.js
