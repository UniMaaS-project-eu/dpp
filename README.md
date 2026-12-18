# UniMaaS - Digital Product Passport (DPP)

## Overview

Digital Product Passport (DPP) is a solution designed to enable secure, verifiable, and interoperable digital product passports in compliance with upcoming EU regulations. The DPP facilitates tracking, registration, and querying of product information across supply chains. The architecture of the solution can be seen on the next figure:

![arch](./img/arch.png)  

### Register flow

The registration flow enables manufacturers and suppliers to create and register a new digital product passport. The flow can be seen on the next sequence diagram:

![registerFlow](./img/productRegistryFlow.png)  

### Update flow

The update flow allows authorized users to update product attributes during its lifecycle. The flow can be seen on the next sequence diagram:

![updateFlow](./img/productUpdateFlow.png)  

### Query flow

The query flow allows authorized users to retrieve DPP data for a given product. The flow can be seen on the next sequence diagram:

![queryFlow](./img/productQueryFlow.png)  

## API documentation (OpenAPI / Swagger)

The DPP integration API (NGSI-LD `Product` operations exposed under `/dpp/ngsi-ld/`) is documented with OpenAPI 3 and Swagger UI.

| Resource | URL |
| -------- | --- |
| Swagger UI | https://unimaas-project-eu.github.io/dpp/ |
| OpenAPI specification | https://unimaas-project-eu.github.io/dpp/openapi.yaml |
| Spec in repository | [`docs/openapi.yaml`](./docs/openapi.yaml) |

After pushing `docs/` to `main`, enable GitHub Pages if it is not already active:

1. Repository **Settings** → **Pages**
2. Source: **Deploy from a branch**
3. Branch: **main** / folder **/docs**
4. Save

Local preview of the OpenAPI file is also possible by opening `docs/index.html` through a static file server from the `docs/` directory (Swagger UI loads `./openapi.yaml`).

> **Note:** This OpenAPI documents the NGSI-LD Product integration surface of the DPP stack. It does not document the Flask HTML UI, Keycloak login flows, Orion subscription administration, or the external blockchain REST API.

## Product models and identifiers

Product definitions live in [`web/product_models.py`](./web/product_models.py). Each model has fixed metadata (manufacturer, durability, etc.), instance fields filled at registration, and lifecycle fields updated later.

### Entity ID pattern

Every NGSI-LD entity uses:

```text
urn:ngsi-ld:Product:{instanceId}
```

`instanceId` is **model-specific** (not always `partNumber`):

| Pilot | Model key | Display name | Identifier field (`idField`) | Example entity id |
| ----- | --------- | ------------ | ---------------------------- | ----------------- |
| ADIENT | `magnum_optimum` | Magnum optimum | `partNumber` | `urn:ngsi-ld:Product:1114567` |
| ADIENT | `europallet` | Europallet | `partNumber` | `urn:ngsi-ld:Product:2224567` |
| ADIENT | `b_container` | B-container | `partNumber` | `urn:ngsi-ld:Product:3334567` |
| CATONE | `catone_truck` | Truck | `plateNumber` | `urn:ngsi-ld:Product:ABC-1234` |
| CATONE | `catone_frozen_goods` | Frozen Goods | `batchNumber` | `urn:ngsi-ld:Product:BATCH-2026-001` |
| AEGEAN | `aegean_commercial_passenger_aircraft_single_aisle` | Commercial Passenger Aircraft - single aisle | `partNumber` | `urn:ngsi-ld:Product:AC-MAAS-01` |
| ANV | `anv_precast_technical_stairs` | Precast Technical Stairs | `partNumber` | `urn:ngsi-ld:Product:ANV-STAIRS-01` |
| ANV | `anv_foundation_footing` | Foundation (footing) | `partNumber` | `urn:ngsi-ld:Product:ANV-FOUNDATION-02` |
| ANV | `anv_precast_parkour_elements` | Precast Parkour Elements | `partNumber` | `urn:ngsi-ld:Product:ANV-PARKOUR-03` |

Default identifier is `partNumber` when a model does not set `idField`.

### Notes by pilot

- **ADIENT:** Magnum / B-container require `returnRatio`; Europallet does not. Lifecycle status values include `manufactured`, `in-use`, `maintenance`, `repaired`, `retired`, `recycled`.
- **CATONE:** Truck uses operational logistics fields (`operationalStatus`, `gpsLocation`, …). Frozen Goods uses cold-chain fields (`storageCategory`, `warehouseDock`, …).
- **AEGEAN:** Includes documentation / compliance / operator-facility attributes. Maintenance clocks (flight hours / cycles) are deferred.
- **ANV:** Stairs uses `dimensions` / `totalCost` / manufacturing CF; Foundation and Parkour use `technicalDocumentationReference` plus lifecycle fields such as `installationDate`, `endOfLifeStatus`, `confidentialityLevel`.

Partner definition documents (source material) are under [`docs/`](./docs/) (`UNIMAAS_*_ProductsDefinition*.docx`).

### Access roles (Keycloak)

Realm roles control registration and edit scope in the UI:

| Role | Access |
| ---- | ------ |
| `admin` / `dpp_admin` | All models; can run **Clean legacy** |
| `adient` | Magnum optimum, Europallet, B-container |
| `catone` | Truck, Frozen Goods |
| `aegean` | Commercial Passenger Aircraft |
| `anv` | Stairs, Foundation, Parkour |

- A user can hold several pilot roles.
- Product owners can always edit products they registered (`registeredBy`).
- Pilot role holders can also edit products of their pilot.
- `./scripts/init-keycloak.sh` creates these roles and can assign full admin access to the demo user.
- Legacy role `testRole1` still grants full model access for older local setups.

### Blockchain mirror

Orion-LD stores the full Product entity. The subscription `urn:ngsi-ld:Subscription:Product-Blockchain-Sync` notifies the Fabric REST API (`/unimaas/sync`), which mirrors the passport fields into the UniMaaS chaincode. The web container creates/refreshes that Sync subscription on startup (legacy create/update subscriptions are removed).

## Deployment

### Requirements

**The following are essential requirements - these must be in place before proceeding:**

- Docker & Docker Compose
- Blockchain with UniMaaS chaincode + API REST already deployed
- Postman (to update DPP product information)
- [.env](.env) file properly configured

### Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/UniMaaS-project-eu/dpp.git
   cd dpp
   ```

 2. Configure environment variables by editing the `.env` file.
 
 3. Start the services:
    ```bash
    docker-compose up -d --build
    ```

    or use the interactive launcher (recommended when you have other projects running):

    ```bash
    chmod +x ./scripts/deploy.sh
    ./scripts/deploy.sh
    ```

    and track them with:

    ```bash
    docker-compose logs -f <service>
    ```
 4. Initialize Keycloak configuration for this project (realm/client/secret in `.env`):
    ```bash
    chmod +x ./scripts/init-keycloak.sh
    ./scripts/init-keycloak.sh
    ```
 5. Ensure the blockchain Sync path is available (`API_REST_URL` / `API_*` pointing at the Fabric REST API). On web startup the app registers `Product-Blockchain-Sync` in Orion-LD automatically. You can still inspect/manage subscriptions with the [Postman collection](./UniMaaS%20-%20DPP.postman_collection.json).
 6. Access the DPP frontend at https://localhost:PORT (replace PORT accordingly, by default, 8080) to register and view DPPs.
 7. Update product information through the UI (owner edit) or Orion-LD endpoints (Postman collection includes create/update examples per pilot).

### Automation scripts

- Full documentation is available in [scripts/README.md](scripts/README.md).
- Main scripts:
  - `scripts/deploy.sh`: interactive full stack deploy (ports/conflicts/health checks).
  - `scripts/init-keycloak.sh`: Keycloak bootstrap for this project (realm + OIDC client + secret sync to `.env`).
  - `deploy.sh`: compatibility wrapper that delegates to `scripts/deploy.sh`.

### Environment variables

The following environment variables are used to configure the Digital Product Passport. Make sure to update the `.env` file accordingly before deploying.

#### Network configuration

| Variable         | Description                              | Default example |
| ---------------- | ---------------------------------------- | --------------- |
| `NETWORK_PREFIX` | Network subnet prefix for Docker network | `172.25.0`      |

#### MongoDB configuration

| Variable              | Description                     | Default example |
| --------------------- | ------------------------------- | --------------- |
| `MONGO_VERSION`       | MongoDB Docker image version    | `4.4`           |
| `MONGO_INTERNAL_PORT` | MongoDB internal container port | `27017`         |
| `MONGO_EXTERNAL_PORT` | MongoDB exposed host port       | `27018`         |
| `MONGO_HOSTNAME`      | MongoDB container hostname      | `mongo`         |

#### FIWARE Orion-LD configuration

| Variable              | Description                   | Default example |
| --------------------- | ----------------------------- | --------------- |
| `ORION_VERSION`       | FIWARE Orion version          | `1.9.0`         |
| `ORION_INTERNAL_PORT` | Container internal port       | `1026`          |
| `ORION_EXTERNAL_PORT` | Exposed port on host          | `1027`          |
| `ORION_HOSTNAME`      | Orion container hostname      | `orion`         |
| `ORION_PROTOCOL`      | Protocol used to access Orion | `http://`       |

#### Web configuration

| Variable                | Description                           | Default example                    |
| ----------------------- | ------------------------------------- | ---------------------------------- |
| `WEB_PROTOCOL`          | Protocol used by the frontend         | `https://`                         |
| `WEB_INTERNAL_HOSTNAME` | Hostname inside Docker network        | `localhost`                        |
| `WEB_HOSTNAME`          | Container hostname                    | `web`                              |
| `WEB_INTERNAL_PORT`     | Internal port inside Docker           | `5000`                             |
| `WEB_EXTERNAL_PORT`     | Exposed port on host machine          | `8080`                             |
| `WEB_SECRET_KEY`        | Secret key for session or JWT         | `e07fb630212d1ec1935c6900148a7067` |
| `WEB_DEBUG`             | Debug mode flag (0 = false, 1 = true) | `1`                                |

#### Keycloak configuration

| Variable                   | Description                            | Default example  |
| -------------------------- | -------------------------------------- | ---------------- |
| `KEYCLOAK_VERSION`         | Keycloak Docker image version          | `25.0.6`         |
| `KEYCLOAK_PROTOCOL`        | Protocol to access Keycloak            | `https://`       |
| `KEYCLOAK_HOSTNAME`        | Keycloak container hostname            | `keycloak-dpp`   |
| `KEYCLOAK_PUBLIC_HOSTNAME` | Hostname to access Keycloak externally | `localhost`      |
| `KEYCLOAK_INTERNAL_PORT`   | Internal container port                | `8443`           |
| `KEYCLOAK_EXTERNAL_PORT`   | Exposed port on host                   | `8444`           |
| `KEYCLOAK_PUBLIC_URL`      | Public Keycloak base URL for OIDC redirects (required by the web app). Locally include the exposed port; behind a reverse proxy use the public host only | `https://localhost:8443` |
| `KEYCLOAK_ADMIN`           | Admin username                         | `admin`          |
| `KEYCLOAK_ADMIN_PASSWORD`  | Admin password                         | `admin`          |
| `KEYCLOAK_CLIENT_ID`       | OAuth2 client ID                       | `unimaas`        |
| `KEYCLOAK_CLIENT_SECRET`   | OAuth2 client secret                   | `(example secret)` |
| `KEYCLOAK_REALM`           | Keycloak realm                         | `unimaas`        |
| `KEYCLOAK_CERT`            | Path to Keycloak TLS certificate       | `keycloak.crt`   |
| `KEYCLOAK_KEY`             | Path to Keycloak TLS key               | `keycloak.key`   |

#### API REST configuration

| Variable            | Description                  | Default example |
| ------------------- | ---------------------------- | --------------- |
| `API_PROTOCOL`      | Protocol used by API REST    | `http://`       |
| `API_HOSTNAME`      | API REST container hostname  | `api`           |
| `API_INTERNAL_PORT` | Internal port in Docker      | `3002`          |
| `API_EXTERNAL_PORT` | Exposed port on host machine | `3002`          |


## Use Guide

### 0. Register client in Keycloak

- Recommended (automated): run `./scripts/init-keycloak.sh`.
- Manual fallback (if you prefer UI):
   - Access `https://localhost:PORT` where `PORT` is `KEYCLOAK_EXTERNAL_PORT` (default: `8444`)
   - Clients -> Create Client -> Add 'unimaas' as Client ID (to match the client defined in the `KEYCLOAK_CLIENT_ID` environment variable from `.env` file, if changed, please change accordingly) -> Name and description fields are optional -> Next -> Turn on 'Client Authentication' -> Next -> Add `https://localhost:8080/*` and `https://[YOUR_IP]:8080/*` in `Valid redirect URIs` and in `Valid post logout redirect URIs` -> Save
   - Once created, go to Clients -> unimaas (or the name you established for the client you just created) -> Credentials -> Copy Client Secret -> Update the `KEYCLOAK_CLIENT_SECRET` environment varibale from the `.env` file -> Save changes

### 1. Access and authentication

- Access the DPP frontend at `https://localhost:PORT` (default port: 8080).  
- Log in or register via Keycloak.  
- Only authorized users can register, *update* **(WIP)**, or query product data.

### 2. Registering a new product

- Navigate to **Register product** and select a product model (grouped by pilot: ADIENT / CATONE / AEGEAN / ANV). Only models allowed by your Keycloak roles are listed.
- Fixed model fields are shown read-only; fill the instance fields for that model.
- The unique identifier depends on the model (`partNumber`, `plateNumber`, or `batchNumber` — see [Product models and identifiers](#product-models-and-identifiers)).
- On submit, the passport is stored in Orion-LD, synced to blockchain, and you are redirected to the product detail page.

### 3. Querying product information

- Use the search interface to filter by model and free text (id, location, status, etc.).
- Open a result to see fixed, instance, and lifecycle attributes.
- Blockchain queries are available through the Fabric REST API (`/unimaas/query?characteristic=…&searchTerm=…`), e.g. `partNumber`, `plateNumber`, `batchNumber`, or `ID`.

### 4. Updating product attributes

- In the UI, the user who registered a product can edit its lifecycle fields.
- Updates can also be sent as NGSI-LD `PATCH …/attrs` (see Postman / OpenAPI). Watched attributes trigger a blockchain Sync.
- Prefer authenticated UI updates for day-to-day use; treat direct broker patches as an integration/testing path.

## Troubleshooting

### Restarting Services

If any service is not responding or behaving unexpectedly, you can restart all services with:

```bash
docker-compose restart
```

To stop all services:

```bash
docker-compose down
```

To start services again:

```bash
docker-compose up -d
```

### Common Issues

* **Ports already in use:** Ensure the ports specified in `.env` are free or change them (e.g., set `ORION_EXTERNAL_PORT=1027` if `1026` is already occupied by another project).
* **Environment variables missing or misconfigured:** Double-check the `.env` file for correct values.
* **Blockchain chaincode not deployed:** Verify that the UniMaaS chaincode is correctly installed and instantiated.
* **Keycloak login issues:** Confirm Keycloak service is running and reachable at the configured hostname and port.
* **Keycloak container crashes with `stack smashing detected`:** use a compatible image tag in `.env` (e.g., `KEYCLOAK_VERSION=25.0.6`).

If issues persist, check logs with:

```bash
docker-compose logs -f
```

Or inspect individual container logs:

```bash
docker-compose logs -f <service-name>
```
