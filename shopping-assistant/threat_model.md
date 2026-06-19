# STRIDE Threat Model Assessment: `shopping-assistant`

This document details the threat modeling assessment performed on the `shopping-assistant` codebase and architecture using the STRIDE methodology.

---

## 1. System Boundaries & Data Flow

### Architecture Components
- **Client/User**: Interacts with the AI assistant through the runtime API.
- **AI Agent (`shopping_assistant`)**: Interprets user prompts, decides tool calls, and formulates responses. Uses the Gemini model (`gemini-flash-latest`).
- **Tool (`redeem_discount_code`)**: Executes discount redemption logic.
- **In-Memory Store**: Holds discount code details (redemption status, redeeming user) and registered user IDs.

### Trust Boundaries
- **External/Internal Boundary**: Between the client input and the agent. Client input is untrusted.
- **Tool Boundary**: The agent executes tools. Inputs to the tools must be validated.
- **Model Boundary**: The model is configured with a system instruction and tools.

```mermaid
graph TD
    Client[Client / User]
    subgraph Trust Boundary
        Agent[shopping_assistant Agent]
        Tool[redeem_discount_code Tool]
        Store[In-Memory Store]
    end

    Client -->|Prompt Input| Agent
    Agent -->|Execute Tool| Tool
    Tool -->|Read/Write State| Store
```

---

## 2. STRIDE Assessment

### 1. Spoofing
- **Description**: An attacker pretends to be a different registered user to redeem a single-use code.
- **Analysis**:
  - The `redeem_discount_code` tool relies on a raw string `user_id` passed by the agent.
  - Any caller can supply a valid registered ID (e.g., `user123`) without proving ownership (no password, token, or session signature verification).
- **Severity**: **High**
- **Mitigation**:
  - Implement token-based authentication (JWT or OAuth2).
  - Extract the authenticated user identity from the request context/session rather than accepting it as an unverified string argument from the LLM tool call.

### 2. Tampering
- **Description**: Bypassing single-use constraints or corrupting the in-memory state.
- **Analysis**:
  - The discount redemption state is stored in a mutable global dictionary `DISCOUNT_CODES`.
  - In a multi-worker or distributed deployment, in-memory state is not shared across processes, allowing potential race conditions and "double-spend" redemptions.
  - Restarting the service resets the state, tampering with historical redemption records.
- **Severity**: **Medium**
- **Mitigation**:
  - Move the state to a transactional database (e.g., Cloud SQL or Firestore).
  - Enforce ACID transactions with optimistic or pessimistic locking to prevent concurrency race conditions.

### 3. Repudiation
- **Description**: A user denies redeeming a code, or administrators cannot audit redemption actions due to lack of logs.
- **Analysis**:
  - There is no persistent audit trail of successful or failed redemptions.
  - Logs are ephemeral console prints, which can be modified or deleted.
- **Severity**: **Medium**
- **Mitigation**:
  - Log every redemption attempt (timestamp, user ID, code, status, client IP/metadata) to a secure, write-only logging platform (e.g., Google Cloud Logging / Cloud Audit Logs).

### 4. Information Disclosure
- **Description**: Leakage of active discount codes, registered user lists, or internal developer credentials.
- **Analysis**:
  - **Credentials**: A simulated Google API key (`api_key="AIzaSyD-mock-key-value-12345"`) is hardcoded in the codebase (`app/agent.py`), creating a leakage risk if committed to git.
  - **Data Leakage**: The valid discount codes (`WELCOME50`, `SUMMER20`) and registered user list are hardcoded. Prompt injection attacks against the Gemini model could trick the agent into outputting all valid codes or the registered user IDs.
- **Severity**: **High**
- **Mitigation**:
  - Retrieve the Gemini API key from a secure secret store (e.g., Secret Manager) at runtime.
  - Do not hardcode lists of codes/users in the system prompt or agent source files; query them via backend services.
  - Add system prompt constraints instructing the agent never to disclose lists of codes or user records.

### 5. Denial of Service (DoS)
- **Description**: Exhausting system memory or LLM api quota.
- **Analysis**:
  - The `redeem_discount_code` tool has no rate limits.
  - An attacker could flood the endpoint, causing excessive LLM billing charges or memory leaks.
- **Severity**: **Low**
- **Mitigation**:
  - Enforce API gateway rate-limiting (e.g., Cloud Armor or API Gateway).
  - Enforce maximum input token lengths.

### 6. Elevation of Privilege
- **Description**: An unauthorized user executes tools or accesses admin features.
- **Analysis**:
  - The agent currently has a single role (customer shopping assistant). If admin tools are added later without access controls, any user could trigger them via the agent interface.
- **Severity**: **Low**
- **Mitigation**:
  - Enforce Role-Based Access Control (RBAC) on the agent runtime APIs.
  - Ensure the agent only has access to tools appropriate for the user's authenticated scope.

---

## 3. Summary of Actions & Recommendations

| Pillar | Threat Description | Severity | Recommended Mitigation |
| :--- | :--- | :--- | :--- |
| **S** | Spoofing registered user IDs | High | Implement authenticated session-based user validation |
| **T** | Concurrency race condition on in-memory state | Medium | Transition to a transactional persistent database (Firestore/Cloud SQL) |
| **R** | Lack of immutable audit logs | Medium | Stream audit logs to a secure, write-only service (Google Cloud Logging) |
| **I** | Hardcoded credentials and prompt disclosure | High | Move keys to Secret Manager; enforce prompt security barriers |
| **D** | Unrestricted tool requests / LLM cost exhaustion | Low | Implement rate limits and input size bounds |
| **E** | Unauthorized access to tools | Low | Apply Role-Based Access Control (RBAC) at the API layer |
