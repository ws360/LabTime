from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional


@dataclass
class Service:
    name: str
    category: str
    cat_class: str
    desc: str
    status: str
    ga_date: Optional[str] = None
    eol_date: Optional[str] = None
    preview_date: Optional[str] = None
    deprecated_date: Optional[str] = None
    replacement: Optional[str] = None
    migration_notes: str = ""
    migration_steps: list[str] = field(default_factory=list)
    source_url: Optional[str] = None   # Microsoft page the end-of-support date came from
    checked_on: Optional[str] = None   # when that date was last checked (YYYY-MM-DD)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "category": self.category,
            "catClass": self.cat_class,
            "desc": self.desc,
            "status": self.status,
            "gaDate": self.ga_date,
            "eolDate": self.eol_date,
            "previewDate": self.preview_date,
            "deprecatedDate": self.deprecated_date,
            "replacement": self.replacement,
            "migrationNotes": self.migration_notes,
            "migrationSteps": self.migration_steps,
            "sourceUrl": self.source_url,
            "checkedOn": self.checked_on,
        }


SERVICES = [
    # ── Compute (EOL / Deprecated) ──
    Service("Azure Cloud Services (Classic)", "Compute", "compute",
            "PaaS platform for hosting scalable web and worker role applications using the classic deployment model.",
            "End of Life", "2012-06-07", "2024-08-31", "2011-02-01", "2022-09-01",
            "Azure App Service / Azure Container Apps / Virtual Machine Scale Sets",
            "Retired. Do not move to Cloud Services (extended support) as a long-term home: it retires on March 31, 2027.",
            ["Assess current deployments", "Choose App Service, Container Apps or Scale Sets", "Repackage and deploy", "Validate, then remove the old deployment"],
            source_url="https://learn.microsoft.com/en-us/azure/reliability/asm-retirement", checked_on="2026-12-23"),

    Service("Azure Service Fabric Mesh", "Compute", "compute",
            "Serverless microservices platform enabling deployment of containerized applications without managing infrastructure.",
            "End of Life", None, "2021-04-28", "2018-04-01", "2021-01-28",
            "Azure Container Apps",
            "Retired while still in preview. Use Azure Container Apps, AKS or Service Fabric managed clusters.",
            ["Containerize remaining workloads", "Create Container Apps environment", "Deploy and configure scaling", "Update CI/CD pipelines"],
            source_url="https://learn.microsoft.com/en-us/azure/service-fabric-mesh", checked_on="2026-12-23"),

    Service("Azure Functions v1", "Compute", "compute",
            "Event-driven serverless compute platform (v1 runtime) for running .NET Framework code triggered by events.",
            "End of Life", "2018-05-01", "2026-09-14", "2016-11-01", "2024-09-14",
            "Azure Functions v4",
            "Functions v1 runs .NET Framework. Upgrade to v4 with .NET 8 isolated worker model.",
            ["Audit function bindings", "Update host.json and project files", "Migrate to .NET 8 isolated model", "Test all triggers and bindings"],
            source_url="https://learn.microsoft.com/en-us/azure/azure-functions/functions-versions", checked_on="2026-12-23"),

    Service("Azure Kubernetes Service (1.27)", "Compute", "compute",
            "Managed Kubernetes cluster service running version 1.27 for container orchestration and microservices deployment.",
            "End of Life", "2023-07-01", "2024-07-31", "2023-04-01", "2024-04-01",
            "A currently supported AKS version",
            "Community support ended July 2024 and long-term support ended July 2025.",
            ["Check the AKS release calendar for supported versions", "Test workloads on the target version", "Upgrade the control plane, then node pools", "Validate pod disruption budgets"],
            source_url="https://learn.microsoft.com/en-us/azure/aks/supported-kubernetes-versions", checked_on="2026-12-23"),

    Service("Azure Batch Rendering", "Compute", "compute",
            "Cloud rendering service with pre-installed 3D graphics software on Batch pool VMs for media and entertainment.",
            "End of Life", "2018-05-01", "2024-02-29", "2017-09-01", "2021-02-24",
            "Azure Batch (standard) with custom images",
            "Batch Rendering VMs with pre-installed software are retired. Use standard Batch pools with custom images.",
            ["Create custom VM images", "Update pool configurations", "Test rendering workloads", "Migrate job templates"],
            source_url="https://learn.microsoft.com/en-us/lifecycle/end-of-support/end-of-support-2024", checked_on="2026-12-23"),

    Service("Azure Container Instances", "Compute", "compute",
            "Run containers on demand without managing servers or an orchestrator.",
            "GA", "2018-04-01", None, "2017-07-01", None,
            None,
            "No Microsoft retirement notice was found. This entry previously listed a \"Classic SKU\" retiring in 2026, which could not be confirmed.",
            [],
            source_url=None, checked_on="2026-12-23"),

    Service("Azure Spring Apps (Basic/Standard)", "Compute", "compute",
            "Managed platform for running Spring Boot microservices with built-in service discovery and config management.",
            "Deprecated", "2020-09-01", "2028-03-31", "2019-10-01", "2025-03-17",
            "Azure Container Apps / AKS",
            "Azure Spring Apps is being retired. Containerize Spring Boot applications and deploy to Container Apps or AKS.",
            ["Containerize Spring Boot apps", "Set up Container Apps environment", "Configure service discovery", "Migrate config server settings"],
            source_url="https://learn.microsoft.com/en-us/azure/spring-apps/basic-standard/retirement-announcement", checked_on="2026-12-23"),

    Service("Azure VM Scale Sets (Uniform Orchestration)", "Compute", "compute",
            "Auto-scaling groups of identical VMs using the legacy Uniform orchestration mode for load-balanced workloads.",
            "GA", "2016-04-01", None, "2015-09-01", None,
            "Azure VM Scale Sets (Flexible Orchestration)",
            "Not retiring. Microsoft recommends Flexible orchestration for new scale sets. The mode cannot be changed after a scale set is created.",
            ["Use Flexible orchestration for new scale sets", "Plan a side-by-side move only if you need Flexible features"],
            source_url="https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-orchestration-modes", checked_on="2026-12-23"),

    # ── Compute (GA) ──
    Service("Azure Virtual Machines", "Compute", "compute",
            "Scalable on-demand virtual machines supporting Linux and Windows for a wide range of computing workloads.",
            "GA", "2013-04-01", None, "2012-06-06", None,
            None, "Core IaaS service. Keep OS images and VM agents updated to supported versions."),

    Service("Azure App Service", "Compute", "compute",
            "Fully managed platform for building, deploying, and scaling web apps, APIs, and mobile backends.",
            "GA", "2015-03-24", None, "2014-01-01", None,
            None, "Core PaaS for web apps. Keep runtime stacks updated to supported versions."),

    Service("Azure Container Apps", "Compute", "compute",
            "Serverless container platform for running microservices and containerized applications with built-in autoscaling.",
            "GA", "2022-05-24", None, "2021-11-02", None,
            None, "Preferred target for containerized workloads not requiring full Kubernetes control."),

    Service("Azure Batch", "Compute", "compute",
            "Cloud-scale job scheduling and compute management for running large-scale parallel and HPC workloads.",
            "GA", "2015-07-09", None, "2014-10-01", None,
            None, "Actively supported. Use for HPC, rendering, and batch processing workloads."),

    Service("Azure Functions v4", "Compute", "compute",
            "Event-driven serverless compute platform (v4 runtime) supporting .NET 8, Node.js 20, Python 3.11, and Java 17.",
            "GA", "2021-11-10", None, "2021-08-01", None,
            None, "Current supported runtime. Keep language workers updated to LTS versions."),

    Service("Azure Virtual Desktop", "Compute", "compute",
            "Desktop and app virtualization service running on Azure for secure remote work across any device.",
            "GA", "2019-09-30", None, "2019-03-21", None,
            None, "GA and actively developed. Successor to Windows Virtual Desktop."),

    Service("Azure VMware Solution", "Compute", "compute",
            "Run VMware workloads natively on Azure with seamless integration to Azure services and management tools.",
            "GA", "2020-08-01", None, "2019-05-01", None,
            None, "For VMware migration and hybrid scenarios. Keeps VMware licensing and tooling."),

    Service("Azure Service Fabric", "Compute", "compute",
            "Distributed systems platform for building and managing scalable, reliable microservices and containers.",
            "GA", "2016-03-31", None, "2015-04-01", None,
            None, "Still supported but consider Azure Container Apps or AKS for new deployments."),

    Service("Azure Dedicated Host", "Compute", "compute",
            "Physical servers dedicated to your organization providing hardware isolation for compliance and licensing needs.",
            "GA", "2019-08-01", None, "2019-05-01", None,
            None, "Use for regulatory compliance requiring physical isolation."),

    Service("Azure Static Web Apps", "Compute", "compute",
            "Managed hosting for static sites and serverless APIs with built-in CI/CD from GitHub and Azure DevOps.",
            "GA", "2021-05-12", None, "2020-05-19", None,
            None, "Free and Standard plans available. Supports React, Angular, Vue, Blazor, and static site generators."),

    Service("Azure Cloud Services (Extended Support)", "Compute", "compute",
            "ARM-based PaaS platform for hosting web and worker roles, extending the Classic Cloud Services lifecycle.",
            "Deprecated", "2021-04-01", "2027-03-31", "2020-10-01", "2025-03-31",
            "Azure App Service / Azure Container Apps / Virtual Machine Scale Sets",
            "Deprecated on March 31, 2025. Fully retires on March 31, 2027.",
            ["Inventory deployments", "Choose a target service", "Repackage and deploy", "Cut over before March 31, 2027"],
            source_url="https://learn.microsoft.com/en-us/azure/cloud-services-extended-support/overview", checked_on="2026-12-23"),

    Service("Azure SignalR Service", "Compute", "compute",
            "Managed real-time messaging service enabling bi-directional communication between servers and connected clients.",
            "GA", "2018-09-01", None, "2018-05-01", None,
            None, "Fully supported. Consider Web PubSub for non-SignalR real-time scenarios."),

    # ── Identity ──
    Service("Azure AD Graph API", "Identity", "identity",
            "RESTful API for programmatic access to Azure Active Directory for user, group, and directory management.",
            "End of Life", "2013-03-01", "2025-08-31", "2012-06-01", "2020-06-30",
            "Microsoft Graph API",
            "Microsoft Graph is the unified API for Azure AD and Microsoft 365. All apps must migrate.",
            ["Audit API calls to Azure AD Graph", "Map endpoints to Microsoft Graph equivalents", "Update authentication to use MSAL", "Test with Microsoft Graph Explorer"],
            source_url="https://learn.microsoft.com/en-us/graph/migrate-azure-ad-graph-overview", checked_on="2026-12-23"),

    Service("Microsoft Entra ID", "Identity", "identity",
            "Cloud identity and access management service providing SSO, MFA, and conditional access (formerly Azure Active Directory).",
            "GA", "2013-04-01", None, "2012-06-01", None,
            None, "Rebranded from Azure Active Directory in 2023. Core identity platform for Microsoft cloud."),

    Service("Microsoft Entra External ID", "Identity", "identity",
            "Customer and partner identity management with customizable sign-up/sign-in experiences for external-facing apps.",
            "GA", "2023-10-01", None, "2023-05-01", None,
            None, "Successor to Azure AD B2C. Provides CIAM capabilities with workforce and external identity in one platform."),

    Service("Azure AD B2C", "Identity", "identity",
            "Consumer identity and access management for building branded authentication experiences in customer-facing apps.",
            "Deprecated", "2016-09-01", None, "2015-09-01", "2025-05-01",
            "Microsoft Entra External ID",
            "Closed to new customers since May 1, 2025. Microsoft supports existing customers until at least May 2030. No final retirement date is listed.",
            ["Assess current B2C policies and user flows", "Create Entra External ID tenant", "Migrate custom policies to External ID", "Update application registrations"],
            source_url="https://learn.microsoft.com/en-us/azure/active-directory-b2c/faq", checked_on="2026-12-23"),

    # ── Media ──
    Service("Azure Media Services", "Media", "media",
            "Cloud-based media processing platform for encoding, packaging, and streaming video and audio content at scale.",
            "End of Life", "2015-04-01", "2024-06-30", "2014-03-01", "2023-06-01",
            "Azure Communication Services / 3rd-party solutions",
            "No direct replacement. Consider Azure Communication Services for real-time, or third-party vendors for VOD/streaming.",
            ["Inventory media workflows", "Evaluate replacement vendors", "Migrate encoding pipelines", "Update streaming endpoints"],
            source_url="https://learn.microsoft.com/en-us/lifecycle/end-of-support/end-of-support-2024", checked_on="2026-12-23"),

    # ── AI/ML ──
    Service("Azure Machine Learning Studio (Classic)", "AI/ML", "ai",
            "Drag-and-drop visual tool for building, training, and deploying machine learning models without writing code.",
            "End of Life", "2015-02-01", "2024-08-31", "2014-06-01", "2021-12-01",
            "Azure Machine Learning",
            "Rebuild experiments in Azure ML (v2) using Python SDK or Designer. Classic workspace data must be exported.",
            ["Export datasets and experiments", "Recreate pipelines in AML v2", "Set up new compute targets", "Validate model performance"],
            source_url="https://learn.microsoft.com/en-us/lifecycle/products/machine-learning-studio-classic", checked_on="2026-12-23"),

    Service("Azure OpenAI Service", "AI/ML", "ai",
            "Managed access to OpenAI language models (GPT-4, GPT-4o, etc.) with enterprise security and compliance.",
            "GA", "2023-01-01", None, "2022-01-01", None,
            None, "Rapidly evolving. Keep models updated as older versions (GPT-3.5, GPT-4 non-turbo) are regularly deprecated."),

    Service("Azure Health Data Services (DICOM)", "AI/ML", "ai",
            "HIPAA-compliant service for ingesting, storing, and retrieving medical imaging data using the DICOM standard.",
            "GA", "2022-10-01", None, "2021-06-01", None,
            None, "DICOM service for medical imaging. HIPAA compliant."),

    Service("Azure AI Services", "AI/ML", "ai",
            "Suite of pre-built AI APIs including vision, speech, language, and decision capabilities (formerly Cognitive Services).",
            "GA", "2016-07-01", None, "2015-01-01", None,
            None, "Rebranded from Cognitive Services. Multi-service resources are the recommended deployment model."),

    Service("Azure AI Search", "AI/ML", "ai",
            "AI-powered cloud search service for full-text search, vector search, and semantic ranking over enterprise content.",
            "GA", "2019-01-01", None, "2014-03-01", None,
            None, "Formerly Azure Cognitive Search. Supports vector search and integrated vectorization for RAG patterns."),

    Service("Azure AI Document Intelligence", "AI/ML", "ai",
            "AI service for extracting text, key-value pairs, tables, and structure from documents using pre-built and custom models.",
            "GA", "2022-09-01", None, "2019-05-01", None,
            None, "Formerly Form Recognizer. V4.0 API is current with document analysis and custom extraction models."),

    Service("Azure Machine Learning", "AI/ML", "ai",
            "Enterprise ML platform for building, training, and deploying machine learning models with MLOps capabilities.",
            "GA", "2022-05-01", None, "2018-09-01", None,
            None, "V2 platform with Python SDK v2, CLI v2, and managed endpoints. Successor to ML Studio Classic."),

    Service("Azure AI Content Safety", "AI/ML", "ai",
            "AI-powered content moderation service detecting harmful content across text and images for responsible AI deployment.",
            "GA", "2023-10-01", None, "2023-05-01", None,
            None, "Use for content moderation in AI applications. Integrates with Azure OpenAI Service."),

    Service("Azure AI Bot Service", "AI/ML", "ai",
            "Platform for building, testing, and deploying intelligent conversational bots across channels like Teams, Slack, and web.",
            "GA", "2018-09-01", None, "2017-05-01", None,
            None, "Integrates with Azure AI services and Copilot Studio. Bot Framework SDK v4 is current."),

    Service("Azure AI Speech", "AI/ML", "ai",
            "Speech-to-text, text-to-speech, translation, and speaker recognition capabilities powered by advanced AI models.",
            "GA", "2018-09-01", None, "2017-05-01", None,
            None, "Part of Azure AI Services. Custom Neural Voice and real-time transcription available."),

    Service("Azure AI Vision", "AI/ML", "ai",
            "Computer vision AI service for image analysis, OCR, spatial analysis, and custom vision model training.",
            "GA", "2018-09-01", None, "2016-04-01", None,
            None, "V4.0 API with Florence foundation model. Supports image captioning, tagging, and object detection."),

    Service("Azure AI Language", "AI/ML", "ai",
            "NLP service for sentiment analysis, entity recognition, key phrase extraction, and custom text classification.",
            "GA", "2021-11-01", None, "2021-05-01", None,
            None, "Consolidates Text Analytics, QnA Maker, and LUIS into a unified language service."),

    Service("Azure AI Translator", "AI/ML", "ai",
            "Real-time text and document translation service supporting over 100 languages with custom terminology support.",
            "GA", "2016-07-01", None, "2015-01-01", None,
            None, "Part of Azure AI Services. Custom Translator available for domain-specific translations."),

    # ── Database ──
    Service("Azure SQL Database DTU Model", "Database", "database",
            "Managed relational database service using bundled DTU (Database Transaction Units) for compute and storage sizing.",
            "GA", "2014-04-01", None, "2013-06-01", None,
            "Azure SQL Database vCore Model (recommended)",
            "DTU model is still supported but vCore offers more flexibility, reserved capacity discounts, and Hyperscale tier.",
            ["Assess current DTU usage", "Map to equivalent vCore tier", "Test workload performance", "Switch using Azure Portal"]),

    Service("Azure Cosmos DB for Table", "Database", "database",
            "Key-value database compatible with Azure Table Storage applications, with global distribution.",
            "GA", "2017-05-01", None, "2016-08-01", None,
            None,
            "No Microsoft retirement notice was found. This entry previously listed a \"legacy\" version retiring in 2027, which could not be confirmed.",
            [],
            source_url=None, checked_on="2026-12-23"),

    Service("Azure Database for MySQL (Single Server)", "Database", "database",
            "Managed MySQL database service (single server deployment) with built-in HA, backups, and patching.",
            "End of Life", "2018-05-01", "2024-09-16", "2017-05-01", None,
            "Azure Database for MySQL - Flexible Server",
            "Retired on September 16, 2024. Use Flexible Server.",
            ["Assess server configuration", "Provision Flexible Server", "Use DMS for migration", "Update connection strings"],
            source_url="https://learn.microsoft.com/en-us/lifecycle/products/azure-database-for-mysql-single-server", checked_on="2026-12-23"),

    Service("Azure Database for PostgreSQL (Single Server)", "Database", "database",
            "Managed PostgreSQL database service (single server) with automated backups, scaling, and security.",
            "End of Life", "2018-05-01", "2025-03-28", "2017-05-01", "2023-03-28",
            "Azure Database for PostgreSQL - Flexible Server",
            "Single Server is retired. Flexible Server is the recommended platform with zone-redundant HA and PgBouncer built-in.",
            ["Evaluate extensions compatibility", "Provision Flexible Server", "Migrate with pg_dump or DMS", "Validate application connectivity"],
            source_url="https://learn.microsoft.com/en-us/lifecycle/end-of-support/end-of-support-2025", checked_on="2026-12-23"),

    Service("Azure Cosmos DB (NoSQL)", "Database", "database",
            "Globally distributed, multi-model NoSQL database with single-digit millisecond latency and 99.999% availability.",
            "GA", "2017-05-10", None, "2015-04-08", None,
            None, "Core NoSQL database. Supports NoSQL, MongoDB, Cassandra, Gremlin, and Table APIs."),

    Service("Azure SQL Managed Instance", "Database", "database",
            "Managed SQL Server instance in the cloud with near-100% compatibility for migration from on-premises.",
            "GA", "2018-10-01", None, "2017-05-01", None,
            None, "Best for SQL Server migrations requiring instance-level features like SQL Agent, CLR, cross-DB queries."),

    Service("Azure Database for MariaDB", "Database", "database",
            "Managed MariaDB database service with built-in HA, backups, and patching for community MariaDB workloads.",
            "End of Life", "2018-12-01", "2025-09-19", "2018-05-01", "2023-12-01",
            "Azure Database for MySQL - Flexible Server",
            "Retired on September 19, 2025. Migrate to Azure Database for MySQL Flexible Server.",
            ["Assess MariaDB compatibility with MySQL", "Provision MySQL Flexible Server", "Use DMS for data migration", "Update application connection strings"],
            source_url="https://learn.microsoft.com/en-us/lifecycle/end-of-support/end-of-support-2025", checked_on="2026-12-23"),

    Service("Azure Cache for Redis", "Database", "database",
            "Managed in-memory data store based on Redis for high-throughput, low-latency caching and messaging.",
            "GA", "2014-05-12", None, "2013-10-01", None,
            None, "Premium and Enterprise tiers offer clustering, persistence, and active geo-replication."),

    Service("Azure SQL Database (vCore)", "Database", "database",
            "Managed relational database with flexible vCore-based compute enabling independent scaling of compute and storage.",
            "GA", "2018-04-01", None, "2017-10-01", None,
            None, "Recommended purchasing model. Supports General Purpose, Business Critical, and Hyperscale tiers."),

    Service("Azure Cosmos DB for MongoDB (vCore)", "Database", "database",
            "MongoDB-compatible managed database with vCore-based provisioning for familiar MongoDB developer experience.",
            "GA", "2023-10-01", None, "2023-03-01", None,
            None, "MongoDB-compatible with vector search support. Ideal for MongoDB migrations to Azure."),

    # ── IoT ──
    Service("Azure IoT Central", "IoT", "iot",
            "Fully managed IoT application platform for connecting, monitoring, and managing IoT devices at scale.",
            "Deprecated", "2020-07-01", "2029-09-20", "2019-03-01", "2026-09-29",
            "Azure IoT Hub / Azure IoT Operations / Microsoft Fabric",
            "The whole service retires on September 20, 2029, announced in September 2026.",
            ["Inventory applications and devices", "Map each scenario to an Azure IoT service", "Move device connectivity first", "Rebuild dashboards, then cut over"],
            source_url="https://mc.merill.net/message/AZ569914", checked_on="2026-12-23"),

    Service("Azure IoT Hub", "IoT", "iot",
            "Managed cloud gateway for bidirectional communication between IoT applications and millions of connected devices.",
            "GA", "2016-02-04", None, "2015-09-29", None,
            None, "Core IoT service. Supports device provisioning, D2C/C2D messaging, and device twins."),

    Service("Azure IoT Edge", "IoT", "iot",
            "Runtime for deploying cloud intelligence and custom logic to IoT edge devices using containerized modules.",
            "GA", "2018-06-27", None, "2017-12-01", None,
            None, "Extend IoT Hub capabilities to edge devices. Supports Functions, ML, and Stream Analytics at the edge."),

    Service("Azure Digital Twins", "IoT", "iot",
            "Platform for creating comprehensive digital models of physical environments including buildings, factories, and infrastructure.",
            "GA", "2020-11-01", None, "2018-09-01", None,
            None, "DTDL-based digital twin graphs. Integrates with IoT Hub and Azure Data Explorer for analytics."),

    Service("Azure Sphere", "IoT", "iot",
            "Secured IoT platform with certified microcontroller chips, custom Linux OS, and cloud security service.",
            "Deprecated", "2020-02-24", "2031-07-31", "2018-04-16", "2026-03-20",
            "Microsoft-recommended partner MCU solutions",
            "The service retires on July 31, 2031. The legacy API and CLI retire earlier, on September 27, 2027.",
            ["Inventory deployed Sphere devices", "Evaluate alternative secured MCU platforms", "Plan device replacement schedule", "Migrate device management"],
            source_url="https://techcommunity.microsoft.com/blog/iotblog/azure-sphere-is-retiring-in-2031---what-you-need-to-know/4504225", checked_on="2026-12-23"),

    Service("Azure Maps", "IoT", "iot",
            "Geospatial APIs for adding maps, search, routing, traffic, and spatial analytics to applications and IoT solutions.",
            "GA", "2018-05-07", None, "2017-12-01", None,
            None, "Replacement for Bing Maps for Enterprise. Supports Creator for indoor mapping."),

    # ── DevOps ──
    Service("Azure DevOps Server 2019", "DevOps", "devops",
            "On-premises DevOps platform providing version control, CI/CD pipelines, work tracking, and artifact management.",
            "Deprecated", "2019-03-05", "2029-04-10", "2018-09-01", "2024-04-09",
            "Azure DevOps Server 2022 / Azure DevOps Services",
            "Mainstream support ended April 9, 2024. Extended support ends April 10, 2029.",
            ["Back up TFS databases", "Run upgrade readiness checks", "Install Azure DevOps Server 2022", "Validate collections and pipelines"],
            source_url="https://learn.microsoft.com/en-us/lifecycle/products/azure-devops-server-2019", checked_on="2026-12-23"),

    Service("Azure Deployment Environments", "DevOps", "devops",
            "Self-service provisioning of pre-configured application infrastructure environments for development teams.",
            "Deprecated", "2023-11-01", "2027-02-22", "2022-10-01", None,
            "Another Microsoft, Azure or partner service (no direct successor)",
            "Retires on February 22, 2027.",
            ["Inventory projects, dev centers and catalogs", "Export environment definitions", "Move provisioning to your CI/CD pipeline", "Remove environments before the retirement date"],
            source_url="https://learn.microsoft.com/en-us/azure/deployment-environments/deployment-environments-retirement-guide", checked_on="2026-12-23"),

    Service("Azure Chaos Studio", "DevOps", "devops",
            "Chaos engineering platform for injecting faults into Azure resources to test application resilience.",
            "GA", "2023-05-01", None, "2021-11-01", None,
            None, "Use for chaos engineering and resilience testing."),

    Service("Azure DevOps Services", "DevOps", "devops",
            "Cloud-hosted DevOps platform providing Boards, Repos, Pipelines, Test Plans, and Artifacts for team collaboration.",
            "GA", "2018-09-10", None, "2013-06-01", None,
            None, "Successor to Visual Studio Team Services (VSTS). Core cloud DevOps platform."),

    Service("Azure DevTest Labs", "DevOps", "devops",
            "Self-service lab environment for provisioning development and test VMs with reusable templates and auto-shutdown.",
            "GA", "2016-05-01", None, "2015-05-01", None,
            None, "Consider Azure Deployment Environments for newer project-based dev environments."),

    Service("Azure Load Testing", "DevOps", "devops",
            "Managed load testing service for generating high-scale traffic to applications and identifying performance bottlenecks.",
            "GA", "2023-06-01", None, "2022-10-01", None,
            None, "Supports Apache JMeter scripts and URL-based tests. Integrates with CI/CD pipelines."),

    # ── Analytics ──
    Service("Azure Application Insights (Classic)", "Analytics", "analytics",
            "Application performance monitoring tool collecting telemetry for diagnostics, analytics, and live metrics.",
            "End of Life", "2015-11-01", "2024-02-29", "2014-11-01", "2023-02-01",
            "Azure Monitor Application Insights (Workspace-based)",
            "Classic resources must be migrated to workspace-based Application Insights backed by Log Analytics.",
            ["Create Log Analytics workspace", "Migrate classic resources", "Update SDK instrumentation", "Reconfigure alerts and dashboards"],
            source_url="https://learn.microsoft.com/en-us/lifecycle/end-of-support/end-of-support-2024", checked_on="2026-12-23"),

    Service("Azure Stream Analytics (V1 streaming units)", "Analytics", "analytics",
            "Real-time stream processing engine for analyzing and transforming data from IoT devices, apps, and infrastructure.",
            "Deprecated", "2016-04-01", None, "2014-10-01", None,
            "Azure Stream Analytics (V2 streaming units)",
            "Microsoft describes V1 streaming units as \"to be deprecated\" and recommends V2. No end date is published.",
            ["Audit current job topologies", "Test V2 compatibility mode", "Migrate streaming queries", "Update output sinks"],
            source_url="https://learn.microsoft.com/en-us/azure/stream-analytics/stream-analytics-streaming-unit-consumption", checked_on="2026-12-23"),

    Service("Azure Synapse Analytics (Dedicated SQL Pool)", "Analytics", "analytics",
            "Enterprise data warehouse using dedicated SQL compute pools for large-scale analytical query processing.",
            "GA", "2020-12-01", None, "2019-11-01", None,
            "Microsoft Fabric (recommended path)",
            "Still supported but Microsoft is directing investment toward Microsoft Fabric for unified analytics.",
            ["Evaluate Fabric Lakehouse", "Test T-SQL compatibility", "Migrate warehousing workloads", "Update data pipelines"]),

    Service("Azure Managed Grafana", "Analytics", "analytics",
            "Fully managed Grafana instance for visualizing metrics, logs, and traces from Azure Monitor and other sources.",
            "GA", "2022-11-01", None, "2022-04-01", None,
            None, "GA and actively maintained. Ensure Grafana version stays current."),

    Service("Azure Data Factory", "Analytics", "analytics",
            "Cloud ETL/ELT service for orchestrating data integration and transformation pipelines across hybrid data sources.",
            "GA", "2016-09-01", None, "2015-02-01", None,
            None, "V2 with mapping data flows is current. Also available within Microsoft Fabric as Data Factory."),

    Service("Azure Databricks", "Analytics", "analytics",
            "Apache Spark-based analytics platform optimized for Azure providing collaborative data engineering and data science.",
            "GA", "2018-03-22", None, "2017-11-01", None,
            None, "Unity Catalog is now the recommended governance layer. Serverless compute GA."),

    Service("Azure Event Hubs", "Analytics", "analytics",
            "Big data streaming platform and event ingestion service capable of receiving millions of events per second.",
            "GA", "2014-10-01", None, "2014-05-01", None,
            None, "Kafka-compatible. Premium and Dedicated tiers for enterprise workloads."),

    Service("Microsoft Fabric", "Analytics", "analytics",
            "Unified analytics platform combining data engineering, warehousing, science, and BI in a single SaaS experience.",
            "GA", "2023-11-15", None, "2023-05-23", None,
            None, "Unified analytics successor integrating Power BI, Data Factory, Synapse, and Data Activator."),

    Service("Azure Data Explorer", "Analytics", "analytics",
            "Fast and scalable data exploration service for real-time analysis of streaming and historical telemetry data.",
            "GA", "2019-02-06", None, "2018-09-01", None,
            None, "Also known as Kusto. Available standalone and as Real-Time Intelligence in Microsoft Fabric."),

    Service("Azure HDInsight", "Analytics", "analytics",
            "Managed open-source analytics service for Hadoop, Spark, Hive, Kafka, and HBase clusters in the cloud.",
            "GA", "2015-02-18", None, "2013-10-01", None,
            None,
            "HDInsight 5.1 is supported with no announced end date. Versions 4.0 and 5.0 retired on March 31, 2025. HDInsight on AKS retired on January 31, 2025.",
            ["Check which version each cluster runs", "Move 4.0 and 5.0 clusters to 5.1"],
            source_url="https://learn.microsoft.com/en-us/azure/hdinsight/hdinsight-component-versioning", checked_on="2026-12-23"),

    Service("Azure Analysis Services", "Analytics", "analytics",
            "Enterprise-grade semantic modeling engine for building reusable tabular data models for BI reporting.",
            "GA", "2017-04-01", None, "2016-08-01", None,
            "Power BI Premium / Microsoft Fabric (recommended)",
            "Still supported but Microsoft recommends Power BI Premium or Microsoft Fabric for new projects.",
            ["Evaluate Power BI Premium or Fabric", "Export tabular models", "Deploy to Power BI service", "Redirect client connections"]),

    Service("Azure Monitor", "Analytics", "analytics",
            "Comprehensive monitoring platform for collecting, analyzing, and acting on telemetry from cloud and on-prem environments.",
            "GA", "2018-09-01", None, "2016-09-01", None,
            None, "Consolidates Log Analytics, Application Insights, and Metrics into unified platform."),

    Service("Azure Log Analytics", "Analytics", "analytics",
            "Log data query and analysis workspace powering Azure Monitor with KQL-based querying at cloud scale.",
            "GA", "2015-04-01", None, "2014-07-01", None,
            None, "Part of Azure Monitor. Workspace-based resources are the current architecture."),

    Service("Azure Time Series Insights", "Analytics", "analytics",
            "IoT analytics platform for storing, visualizing, and querying time-series data from connected devices and systems.",
            "End of Life", "2017-11-15", "2024-07-07", "2017-04-01", "2022-09-01",
            "Azure Data Explorer / Microsoft Fabric Real-Time Intelligence",
            "TSI Gen1 and Gen2 are both retired. Migrate to Azure Data Explorer or Fabric Real-Time Intelligence.",
            ["Export historical data from TSI", "Set up Azure Data Explorer cluster", "Migrate ingestion pipelines from IoT Hub/Event Hub", "Recreate dashboards and queries in KQL"],
            source_url="https://azure.microsoft.com/updates/we-re-retiring-azure-time-series-insights-on-7-july-2024-transition-to-azure-data-explorer", checked_on="2026-12-23"),

    Service("Power BI Embedded", "Analytics", "analytics",
            "Analytics embedding service for integrating interactive Power BI reports, dashboards, and visuals into custom applications.",
            "GA", "2017-07-01", None, "2016-05-01", None,
            None, "A and EM SKUs available. Consider Fabric capacity for unified analytics."),

    # ── Storage ──
    Service("Azure Data Lake Storage Gen1", "Storage", "storage",
            "Enterprise-scale data lake optimized for big data analytics with hierarchical file system and HDFS compatibility.",
            "End of Life", "2016-11-01", "2024-02-29", "2015-09-01", "2021-02-01",
            "Azure Data Lake Storage Gen2",
            "ADLS Gen1 is fully retired. All data must be on Gen2 (hierarchical namespace on Blob Storage).",
            ["Inventory data and ACLs", "Set up Gen2 with HNS", "Use WANdisco or AzCopy for migration", "Update analytics pipelines"],
            source_url="https://learn.microsoft.com/en-us/lifecycle/products/azure-data-lake-storage-gen1", checked_on="2026-12-23"),

    Service("Azure Blob Storage", "Storage", "storage",
            "Massively scalable object storage for unstructured data including text, binary, images, and streaming media.",
            "GA", "2010-02-01", None, "2008-10-01", None,
            None, "Core storage service. Hot, Cool, Cold, and Archive access tiers available."),

    Service("Azure Files", "Storage", "storage",
            "Fully managed cloud file shares accessible via SMB, NFS, and REST protocols from anywhere.",
            "GA", "2015-10-01", None, "2014-05-01", None,
            None, "Supports SMB 3.1.1 and NFS 4.1. Use Azure File Sync for hybrid scenarios."),

    Service("Azure Data Lake Storage Gen2", "Storage", "storage",
            "Enterprise data lake with hierarchical namespace on Azure Blob Storage for big data analytics workloads.",
            "GA", "2019-02-07", None, "2018-06-01", None,
            None, "Successor to ADLS Gen1. Built on Blob Storage with hierarchical namespace."),

    Service("Azure Managed Disks", "Storage", "storage",
            "Block-level storage volumes managed by Azure for use with VMs, offering SSD and HDD tiers.",
            "GA", "2017-02-08", None, "2016-09-01", None,
            None, "Ultra Disk, Premium SSD v2, Premium SSD, Standard SSD, and Standard HDD tiers available."),

    Service("Azure NetApp Files", "Storage", "storage",
            "Enterprise-grade NAS file storage powered by NetApp ONTAP for demanding file-based workloads.",
            "GA", "2019-05-28", None, "2018-11-01", None,
            None, "Ideal for SAP HANA, HPC, and enterprise file workloads requiring sub-millisecond latency."),

    Service("Azure Queue Storage", "Storage", "storage",
            "Simple message queuing service for storing large numbers of messages for asynchronous processing.",
            "GA", "2010-02-01", None, "2008-10-01", None,
            None, "Simple queue for decoupling. Consider Azure Service Bus for advanced messaging features."),

    Service("Azure Table Storage", "Storage", "storage",
            "NoSQL key-value store for semi-structured datasets with schemaless design and massive scale.",
            "GA", "2010-02-01", None, "2008-10-01", None,
            None, "Consider Azure Cosmos DB for Table for global distribution and SLA guarantees."),

    Service("Azure Storage Mover", "Storage", "storage",
            "Managed migration service for moving on-premises file and object data into Azure Storage at scale.",
            "GA", "2023-06-01", None, "2022-10-01", None,
            None, "Use for scheduled or one-time data migration from NFS/SMB to Azure Blob or Files."),

    # ── Security ──
    Service("Azure Site Recovery (Classic)", "Security", "security",
            "Disaster recovery service orchestrating replication, failover, and recovery of VMs and physical servers.",
            "End of Life", "2014-07-01", "2026-03-15", "2013-01-01", "2023-03-15",
            "Azure Site Recovery (Modernized)",
            "The classic experience for VMware and physical machines is no longer supported. Move to the modernized experience.",
            ["Inventory protected VMs", "Create modernized vault", "Re-enable replication", "Test failover"],
            source_url="https://learn.microsoft.com/en-us/azure/site-recovery/vmware-physical-azure-classic-deprecation", checked_on="2026-12-23"),

    Service("Azure Confidential Ledger", "Security", "security",
            "Tamper-proof, cryptographically verifiable data store backed by hardware-secured enclaves for audit trails.",
            "GA", "2022-05-01", None, "2021-05-01", None,
            None, "Tamper-proof ledger service. Consider for audit trail and compliance use cases."),

    Service("Microsoft Defender for Cloud", "Security", "security",
            "Cloud-native application protection platform providing security posture management and threat protection across multi-cloud.",
            "GA", "2016-07-01", None, "2015-02-01", None,
            None, "Formerly Azure Security Center. Covers Azure, AWS, and GCP workloads."),

    Service("Azure Key Vault", "Security", "security",
            "Cloud service for securely storing and managing secrets, encryption keys, and certificates used by applications.",
            "GA", "2015-06-24", None, "2014-11-01", None,
            None, "Standard and Premium (HSM-backed) tiers. Use Managed HSM for FIPS 140-2 Level 3."),

    Service("Microsoft Sentinel", "Security", "security",
            "Cloud-native SIEM and SOAR platform providing AI-powered security analytics and automated threat response.",
            "GA", "2019-09-24", None, "2019-02-01", None,
            None, "Formerly Azure Sentinel. Now supports multi-workspace and Unified SOC with Defender XDR."),

    Service("Azure Information Protection (Office add-in)", "Security", "security",
            "Data classification and protection service for labeling and encrypting documents and emails based on sensitivity.",
            "End of Life", "2017-03-01", "2024-04-11", "2016-07-01", "2023-04-11",
            "Microsoft Purview Information Protection",
            "The unified labeling add-in for Office is retired. Use the labeling built into Microsoft 365 apps.",
            ["Audit current AIP label policies", "Configure Microsoft Purview labels", "Deploy built-in labeling in M365 apps", "Remove AIP client"],
            source_url="https://techcommunity.microsoft.com/t5/microsoft-security-blog/retirement-notification-for-the-azure-information-protection-unified/ba-p/3791908", checked_on="2026-12-23"),

    Service("Azure Backup", "Security", "security",
            "Enterprise backup service providing simple, secure, and cost-effective solutions for protecting data in Azure.",
            "GA", "2014-09-01", None, "2013-10-01", None,
            None, "Supports VMs, SQL, SAP HANA, Files, Blobs, Disks, and Kubernetes backup."),

    Service("Azure Site Recovery (Modernized)", "Security", "security",
            "Disaster recovery service orchestrating replication, failover, and recovery of VMs across Azure regions.",
            "GA", "2016-09-01", None, "2014-07-01", None,
            None, "Modernized experience is current. Supports Azure-to-Azure, VMware, and Hyper-V DR scenarios."),

    # ── Networking ──
    Service("Azure Operator Nexus", "Networking", "network",
            "Hybrid cloud platform purpose-built for telecom operators to run network functions and workloads at the edge.",
            "Preview", None, None, "2023-06-01", None,
            None, "Preview service for telecom operators. Evaluate for 5G core workloads."),

    Service("Azure Virtual Network", "Networking", "network",
            "Foundational networking service enabling isolated cloud networks with subnets, route tables, and network security.",
            "GA", "2014-01-01", None, "2012-06-01", None,
            None, "Core networking service. Foundational to all Azure network architectures."),

    Service("Azure Load Balancer", "Networking", "network",
            "Layer 4 load balancer delivering high availability and network performance for TCP and UDP applications.",
            "GA", "2014-05-12", None, "2013-01-01", None,
            None, "Basic SKU has been retired (Sept 2025). Use Standard SKU for all new deployments."),

    Service("Azure Application Gateway", "Networking", "network",
            "Layer 7 load balancer and web application firewall for managing traffic to web applications.",
            "GA", "2015-06-01", None, "2014-12-01", None,
            None, "V1 SKU has been retired (April 2026). Use V2 SKU for autoscaling and zone redundancy."),

    Service("Azure Front Door", "Networking", "network",
            "Global load balancer and CDN providing fast, secure, and scalable web application delivery at the edge.",
            "GA", "2019-04-01", None, "2018-09-01", None,
            None, "Standard/Premium tiers are current. Classic tier being retired March 2027."),

    Service("Azure ExpressRoute", "Networking", "network",
            "Private dedicated network connection from on-premises to Azure datacenters bypassing the public internet.",
            "GA", "2014-05-12", None, "2013-06-01", None,
            None, "Core hybrid connectivity service. Keep circuits and peering configurations current."),

    Service("Azure VPN Gateway", "Networking", "network",
            "Managed gateway service for sending encrypted traffic between Azure virtual networks and on-premises locations.",
            "GA", "2014-05-12", None, "2013-01-01", None,
            None, "Core connectivity service. Basic SKU retirement in progress — use VpnGw1 or higher for new deployments."),

    Service("Azure DNS", "Networking", "network",
            "High-performance DNS hosting service providing ultra-fast DNS responses and domain management on Azure.",
            "GA", "2016-09-26", None, "2015-05-01", None,
            None, "Supports public and private DNS zones. Actively maintained."),

    Service("Azure Firewall", "Networking", "network",
            "Cloud-native network security service providing stateful firewall-as-a-service with built-in HA and scalability.",
            "GA", "2018-09-24", None, "2018-02-01", None,
            None, "Premium SKU adds IDS/IPS and TLS inspection. Keep policy rules current."),

    Service("Azure CDN (Classic from Edgio)", "Networking", "network",
            "Content delivery network service powered by Edgio (formerly Verizon/Akamai) for caching and accelerating content.",
            "End of Life", "2015-04-01", "2025-01-15", "2014-07-01", None,
            "Azure Front Door",
            "Shut down on January 15, 2025, earlier than first planned. Use Azure Front Door Standard or Premium.",
            ["Inventory CDN endpoints and custom domains", "Create Azure Front Door profile", "Migrate routing rules and caching policies", "Update DNS CNAME records"],
            source_url="https://learn.microsoft.com/en-us/azure/cdn/edgio-retirement-faq", checked_on="2026-12-23"),

    Service("Azure Private Link", "Networking", "network",
            "Private connectivity to Azure services through private endpoints within your virtual network.",
            "GA", "2020-02-01", None, "2019-09-01", None,
            None, "Recommended for securing access to Azure PaaS services over private network."),

    Service("Azure Traffic Manager", "Networking", "network",
            "DNS-based traffic routing service distributing traffic across global Azure regions for high availability.",
            "GA", "2014-05-12", None, "2013-01-01", None,
            None, "Consider Azure Front Door for new deployments requiring both CDN and global load balancing."),

    Service("Azure DDoS Protection", "Networking", "network",
            "Managed DDoS protection service with adaptive tuning to defend Azure resources against volumetric attacks.",
            "GA", "2018-03-01", None, "2017-09-01", None,
            None, "Network Protection and IP Protection tiers available for different workload sizes."),

    Service("Azure Bastion", "Networking", "network",
            "Fully managed PaaS service enabling secure RDP and SSH access to VMs without exposing public IP addresses.",
            "GA", "2019-11-04", None, "2019-06-01", None,
            None, "Developer SKU available for dev/test. Standard SKU for production."),

    Service("Azure Virtual WAN", "Networking", "network",
            "Unified networking service connecting branches, VPNs, ExpressRoute, and remote users through a hub-and-spoke topology.",
            "GA", "2018-10-01", None, "2018-05-01", None,
            None, "Consolidates SD-WAN, VPN, ExpressRoute, and firewall into unified architecture."),

    Service("Azure NAT Gateway", "Networking", "network",
            "Managed outbound connectivity resource providing SNAT for virtual network subnets without load balancer dependency.",
            "GA", "2020-05-01", None, "2019-11-01", None,
            None, "Recommended for reliable outbound connectivity from VNets."),

    Service("Azure Network Watcher", "Networking", "network",
            "Network monitoring and diagnostics service for troubleshooting VMs, VPNs, and connection issues in Azure networks.",
            "GA", "2017-06-01", None, "2016-11-01", None,
            None, "Includes packet capture, flow logs, connection monitor, and topology visualization."),

    # ── Integration ──
    Service("Azure Logic Apps (Integration Service Environment)", "Integration", "integration",
            "Workflow automation service running in an isolated Integration Service Environment with VNET access.",
            "End of Life", "2019-05-01", "2024-08-31", "2018-09-01", "2022-11-01",
            "Azure Logic Apps (Standard)",
            "ISE is retired. Move to Logic Apps Standard. The Logic Apps Consumption plan itself is not affected.",
            ["Export workflow definitions", "Create Standard logic app", "Reconfigure connectors", "Test VNET connectivity"],
            source_url="https://techcommunity.microsoft.com/blog/appsonazureblog/post-retirement-action-for-azure-app-service-v1-v2-logic-apps/4233407", checked_on="2026-12-23"),

    Service("Azure Notification Hubs (Basic tier)", "Integration", "integration",
            "Scalable push notification engine for sending targeted notifications to mobile devices across platforms.",
            "GA", "2015-03-01", None, "2013-01-01", None,
            None,
            "No Microsoft retirement notice was found. Microsoft still documents Free, Basic and Standard tiers.",
            [],
            source_url="https://learn.microsoft.com/en-us/azure/notification-hubs/change-pricing-tier", checked_on="2026-12-23"),

    Service("Azure API Management (Consumption tier)", "Integration", "integration",
            "Serverless API gateway for publishing, securing, and analyzing APIs with pay-per-execution pricing.",
            "GA", "2019-04-01", None, "2018-09-01", None,
            None, "Consumption tier is GA. Consider Standard v2 for new deployments with VNET support."),

    Service("Azure Service Bus", "Integration", "integration",
            "Enterprise message broker with queues and publish-subscribe topics for decoupling applications and services.",
            "GA", "2011-09-14", None, "2011-01-01", None,
            None, "Core messaging service. Premium tier offers VNET integration and JMS 2.0 support."),

    Service("Azure Event Grid", "Integration", "integration",
            "Serverless event routing service enabling reactive event-driven architectures with pub/sub and push delivery.",
            "GA", "2018-01-01", None, "2017-08-01", None,
            None, "V2 (namespace topics) supports pull delivery and MQTT broker. System topics for Azure events."),

    Service("Azure Logic Apps (Standard)", "Integration", "integration",
            "Single-tenant workflow automation platform with VNET integration and stateful/stateless workflow support.",
            "GA", "2021-11-01", None, "2021-05-01", None,
            None, "Successor to ISE-based Logic Apps. Runs on Azure Functions runtime with VNET support."),

    Service("Azure Communication Services", "Integration", "integration",
            "Cloud platform for adding voice, video, chat, SMS, and email communication capabilities to applications.",
            "GA", "2021-03-29", None, "2020-09-22", None,
            None, "Replacement for some Azure Media Services real-time communication scenarios."),

    # ── Management & Governance ──
    Service("Azure Policy", "Management", "management",
            "Governance service for creating, assigning, and managing policies that enforce rules and compliance across Azure resources.",
            "GA", "2018-10-01", None, "2017-10-01", None,
            None, "Core governance tool. Use with Azure initiatives for compliance at scale."),

    Service("Azure Blueprints", "Management", "management",
            "Declarative service for orchestrating deployment of ARM templates, policies, RBAC, and resource groups as a package.",
            "Deprecated", "2019-01-01", "2027-01-31", "2018-09-01", "2023-09-14",
            "Azure Deployment Stacks / Template Specs",
            "Extended from July 11, 2026 to January 31, 2027, but features are already being switched off in phases. Definitions and assignments not exported by then are deleted.",
            ["Audit existing blueprint definitions", "Convert to Bicep/ARM templates", "Create Deployment Stacks", "Assign managed policies separately"],
            source_url="https://learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement", checked_on="2026-12-23"),

    Service("Azure Arc", "Management", "management",
            "Hybrid and multi-cloud management platform extending Azure services and governance to any infrastructure.",
            "GA", "2020-09-22", None, "2019-11-01", None,
            None, "Manages servers, Kubernetes, data services, and SQL across hybrid and multi-cloud."),

    Service("Azure Cost Management", "Management", "management",
            "Financial management platform for monitoring, allocating, and optimizing cloud spending across Azure and multi-cloud.",
            "GA", "2018-10-01", None, "2017-12-01", None,
            None, "Integrated with Azure portal. Supports AWS and GCP cost analysis."),

    Service("Azure Advisor", "Management", "management",
            "Personalized cloud consultant providing recommendations for reliability, security, performance, cost, and operations.",
            "GA", "2017-01-01", None, "2016-04-01", None,
            None, "Review recommendations regularly for optimization opportunities."),

    Service("Azure Migrate", "Management", "management",
            "Central hub for discovering, assessing, and migrating on-premises servers, databases, and applications to Azure.",
            "GA", "2018-06-01", None, "2017-07-01", None,
            None, "Supports VMware, Hyper-V, physical server, and database migration scenarios."),

    Service("Azure Lighthouse", "Management", "management",
            "Cross-tenant management platform enabling service providers to manage customer Azure resources at scale.",
            "GA", "2019-11-04", None, "2019-07-01", None,
            None, "Use for MSP scenarios. Supports Azure delegated resource management."),

    Service("Azure Resource Manager", "Management", "management",
            "Deployment and management service providing a consistent management layer for creating and organizing Azure resources.",
            "GA", "2015-05-01", None, "2014-04-01", None,
            None, "Foundation of Azure resource management. Bicep is the recommended authoring language for templates."),

    Service("Azure Monitor (SCOM MI)", "Management", "management",
            "Managed instance of System Center Operations Manager in Azure for monitoring on-premises and cloud workloads.",
            "GA", "2024-01-01", None, "2023-04-01", None,
            None, "Cloud-managed SCOM for organizations with existing SCOM investments."),

    # ── Compute (Additional) ──
    Service("Azure Container Registry", "Compute", "compute",
            "Managed Docker container registry for storing and managing container images and OCI artifacts.",
            "GA", "2017-10-01", None, "2016-11-01", None,
            None, "Core container infrastructure. Premium tier offers geo-replication, content trust, and private endpoints."),

    Service("Azure Kubernetes Fleet Manager", "Compute", "compute",
            "Multi-cluster management platform for coordinating updates, workload placement, and load balancing across AKS clusters.",
            "GA", "2024-04-01", None, "2023-06-01", None,
            None, "Use for managing multiple AKS clusters with consistent updates and cross-cluster load balancing."),

    Service("Azure Kubernetes Service (1.28)", "Compute", "compute",
            "Managed Kubernetes cluster service running version 1.28 for container orchestration and microservices deployment.",
            "End of Life", "2023-11-01", "2025-01-31", "2023-08-01", "2024-07-01",
            "A currently supported AKS version",
            "Community support ended January 2025 and long-term support ended February 2026.",
            ["Check the AKS release calendar for supported versions", "Test workloads on the target version", "Upgrade the control plane, then node pools", "Validate pod disruption budgets"],
            source_url="https://learn.microsoft.com/en-us/azure/aks/supported-kubernetes-versions", checked_on="2026-12-23"),

    Service("Azure Functions v3", "Compute", "compute",
            "Event-driven serverless compute platform (v3 runtime) supporting .NET 6, Node.js 14, Python 3.9, and Java 11.",
            "End of Life", "2020-12-01", "2022-12-13", "2020-08-01", None,
            "Azure Functions v4",
            "Versions 2.x and 3.x are out of support. Upgrade to v4 with a supported language version.",
            ["Audit function app runtime version", "Update host.json to v4", "Migrate to supported language versions", "Test all triggers and bindings"],
            source_url="https://learn.microsoft.com/en-us/azure/azure-functions/functions-versions", checked_on="2026-12-23"),

    # ── Identity (Additional) ──
    Service("Microsoft Entra Verified ID", "Identity", "identity",
            "Decentralized identity service for issuing and verifying digital credentials based on open standards.",
            "GA", "2022-08-01", None, "2021-04-01", None,
            None, "Part of Microsoft Entra. Use for verifiable credentials and decentralized identity scenarios."),

    Service("Microsoft Entra Permissions Management", "Identity", "identity",
            "Cloud infrastructure entitlement management (CIEM) for discovering and remediating excessive permissions across multi-cloud.",
            "GA", "2022-07-01", None, "2021-11-01", None,
            None, "Covers Azure, AWS, and GCP. Use to right-size permissions and enforce least privilege."),

    Service("Microsoft Entra Private Access", "Identity", "identity",
            "Zero trust network access solution replacing legacy VPN for secure access to private apps and resources.",
            "GA", "2024-07-01", None, "2023-07-01", None,
            None, "Part of Global Secure Access. Replaces per-app VPN with identity-centric access."),

    Service("Microsoft Entra Internet Access", "Identity", "identity",
            "Secure web gateway providing identity-aware protection for internet and SaaS application traffic.",
            "GA", "2024-07-01", None, "2023-07-01", None,
            None, "Part of Global Secure Access. Integrates with Conditional Access for internet traffic security."),

    # ── AI/ML (Additional) ──
    Service("Azure AI Foundry", "AI/ML", "ai",
            "Unified platform for building, evaluating, and deploying generative AI solutions with model catalog and prompt engineering.",
            "GA", "2024-11-01", None, "2023-11-01", None,
            None, "Formerly Azure AI Studio. Central hub for Azure OpenAI, model catalog, and AI app development."),

    # ── Database (Additional) ──
    Service("Azure Database for PostgreSQL - Flexible Server", "Database", "database",
            "Managed PostgreSQL with zone-redundant HA, built-in PgBouncer, and intelligent performance tuning.",
            "GA", "2021-09-01", None, "2020-10-01", None,
            None, "Successor to Single Server. Supports PostgreSQL 13-16 with built-in connection pooling and HA."),

    Service("Azure Database for MySQL - Flexible Server", "Database", "database",
            "Managed MySQL with flexible compute, zone-redundant HA, and same-zone high availability options.",
            "GA", "2021-09-01", None, "2020-09-01", None,
            None, "Successor to Single Server. Supports MySQL 5.7 and 8.0 with improved cost optimization."),

    Service("Azure Cosmos DB for PostgreSQL", "Database", "database",
            "Distributed PostgreSQL database powered by Citus for multi-tenant apps, real-time analytics, and high-throughput workloads.",
            "GA", "2023-10-01", None, "2022-10-01", None,
            None, "Formerly Hyperscale (Citus). Distributed PostgreSQL with sharding and columnar storage."),

    # ── Networking (Additional) ──
    Service("Azure Private 5G Core", "Networking", "network",
            "Azure service for deploying and managing private 5G and 4G LTE mobile networks at enterprise edge locations.",
            "GA", "2022-08-01", None, "2022-03-01", None,
            None, "Deploy private mobile networks with SIM management and integration with Azure Arc."),

    Service("Azure Route Server", "Networking", "network",
            "Managed service enabling dynamic routing between network virtual appliances and Azure virtual networks via BGP.",
            "GA", "2021-11-01", None, "2021-03-01", None,
            None, "Use for SD-WAN integration and dynamic routing with NVAs without UDR management."),

    Service("Azure Application Gateway (V1 SKU)", "Networking", "network",
            "First-generation layer 7 load balancer for web application traffic management and WAF protection.",
            "End of Life", "2015-06-01", "2026-04-28", "2014-12-01", "2024-04-28",
            "Azure Application Gateway V2 SKU",
            "V1 SKU has been retired. Migrate to V2 for autoscaling, zone redundancy, and improved performance.",
            ["Assess current V1 configuration", "Deploy V2 Application Gateway", "Migrate listeners and rules", "Update DNS and traffic routing"],
            source_url="https://learn.microsoft.com/en-us/azure/application-gateway/v1-retirement", checked_on="2026-12-23"),

    Service("Azure Load Balancer (Basic SKU)", "Networking", "network",
            "Basic tier layer 4 load balancer with limited features and no SLA for distributing TCP/UDP traffic.",
            "End of Life", "2014-05-12", "2025-09-30", "2013-01-01", "2024-03-01",
            "Azure Load Balancer (Standard SKU)",
            "Basic SKU has been retired. Migrate to Standard SKU for SLA, availability zones, and outbound rules.",
            ["Inventory Basic load balancers", "Deploy Standard load balancers", "Migrate backend pools and health probes", "Update NSG rules for Standard SKU"],
            source_url="https://learn.microsoft.com/en-us/lifecycle/end-of-support/end-of-support-2025", checked_on="2026-12-23"),

    Service("Azure Front Door (Classic)", "Networking", "network",
            "Global load balancer and CDN providing web application acceleration using the legacy Classic tier.",
            "Deprecated", "2019-04-01", "2027-03-31", "2018-09-01", "2025-04-01",
            "Azure Front Door Standard/Premium",
            "Classic tier is being retired. Migrate to Standard or Premium tier for enhanced features and WAF v2.",
            ["Inventory Classic profiles and endpoints", "Create Standard/Premium profile", "Migrate routing rules and caching", "Update DNS CNAME records"],
            source_url="https://learn.microsoft.com/en-us/azure/frontdoor/classic-retirement-faq", checked_on="2026-12-23"),

    Service("Azure VPN Gateway (Basic SKU)", "Networking", "network",
            "Basic tier VPN gateway for simple site-to-site and point-to-site connectivity with limited throughput.",
            "GA", "2014-05-12", None, "2013-01-01", None,
            None,
            "Not retiring, according to Microsoft. It has no SLA and is not intended for production. The Basic SKU public IP address is a separate resource and is being retired.",
            [],
            source_url="https://learn.microsoft.com/en-us/azure/vpn-gateway/gateway-sku-consolidation", checked_on="2026-12-23"),

    # ── Security (Additional) ──
    Service("Azure Managed HSM", "Security", "security",
            "FIPS 140-2 Level 3 validated hardware security module for cryptographic key management with full key control.",
            "GA", "2021-02-01", None, "2020-09-01", None,
            None, "Use when FIPS 140-2 Level 3 compliance is required. Single-tenant HSM with customer-controlled keys."),

    # ── Management & Governance (Additional) ──
    Service("Azure Deployment Stacks", "Management", "management",
            "Azure-native resource management for deploying and managing resources as a single unit with deny assignments.",
            "GA", "2024-04-01", None, "2023-06-01", None,
            None, "Successor to Azure Blueprints. Supports deny assignments and managed deployment lifecycle."),

    Service("Azure Update Manager", "Management", "management",
            "Unified update management service for patching Windows and Linux VMs across Azure, on-premises, and multi-cloud.",
            "GA", "2023-09-01", None, "2023-03-01", None,
            None, "Successor to Azure Automation Update Management. Natively integrated, no Log Analytics dependency."),

    Service("Azure Automation", "Management", "management",
            "Cloud automation service for process automation, configuration management, and update management using runbooks.",
            "GA", "2015-11-01", None, "2014-04-01", None,
            None, "Update Management feature deprecated in favor of Azure Update Manager. Runbooks and DSC still fully supported."),

    # ── Integration (Additional) ──
    Service("Azure API Center", "Integration", "integration",
            "Centralized API inventory and governance platform for tracking, discovering, and managing APIs across the organization.",
            "GA", "2024-06-01", None, "2023-10-01", None,
            None, "Use for enterprise API governance. Integrates with API Management for runtime policies."),

    Service("Azure Web PubSub", "Integration", "integration",
            "Managed WebSocket service enabling real-time bi-directional messaging between servers and connected clients.",
            "GA", "2021-11-16", None, "2021-04-01", None,
            None, "Use for WebSocket-based real-time scenarios. Consider SignalR Service for ASP.NET applications."),

    # ── Storage (Additional) ──
    Service("Azure Elastic SAN", "Storage", "storage",
            "Cloud-native storage area network providing iSCSI access to scalable block storage for large-scale workloads.",
            "GA", "2023-10-01", None, "2022-10-01", None,
            None, "Use for large-scale block storage workloads. Supports up to 100 TiB per volume group."),
]
