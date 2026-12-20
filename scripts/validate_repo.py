#!/usr/bin/env python3
"""Static repository checks for EVOLUÇÃO ABSOLUTA."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
errors = []
required = [
    "README.md", "CHANGELOG.md", "docs/CONTINUOUS_IMPROVEMENT_AUDIT.md", "docs/PROJECT_HEALTH_AUDIT.md", "ea.py", "ea.bat", "ea.sh",
    "tests/test_release_workflow_contract.py", ".github/workflows/release.yml",
    "scripts/security_policy.py", "tests/test_security_policy.py", "docs/THREAT_MODEL.md", "docs/SECURITY_POLICY.md",
    "scripts/tool_gateway.py", "tests/test_tool_gateway.py", "docs/TOOL_GATEWAY.md",
    "scripts/adapter_contract.py", "tests/test_adapter_contract.py", "docs/ADAPTER_CONTRACT.md",
    "scripts/adapter_runtime.py", "tests/test_adapter_runtime.py", "docs/ADAPTER_RUNTIME.md",
    "scripts/persistent_call_limiter.py", "tests/test_persistent_call_limiter.py", "docs/V12_11_RESILIENCE.md",
    "scripts/recovery_coordinator.py", "tests/test_recovery_coordinator.py", "docs/RECOVERY_COORDINATOR.md",
    "scripts/execution_audit.py", "tests/test_execution_audit.py", "tests/test_cli_audit.py", "docs/EXECUTION_AUDIT.md",
    "scripts/build_distribution.py", "scripts/verify_distribution.py",
    "tests/test_portable_distribution.py", "docs/DISTRIBUTION.md", "docs/PLATFORM_GUIDES.md",
    "prompts/EVOLUCAO_ABSOLUTA_V10.md", "prompts/EVOLUCAO_ABSOLUTA_V11.md",
    "prompts/EVOLUCAO_ABSOLUTA_V12_MESTRE_CONSOLIDADO_CANDIDATO.md", "prompts/EVOLUCAO_ABSOLUTA_V11_CHATGPT_PROJECT_BOOTSTRAP.md", "docs/V12_TRACEABILITY_MATRIX.md", "docs/V12_1_BEHAVIORAL_LAB.md", "docs/V12_2_BLIND_EVALUATION.md", "docs/V12_2_BLIND_EVALUATION_RUBRIC.md", "docs/V12_3_INTER_RATER_AGREEMENT.md", "docs/V12_4_ADJUDICATION.md",
    "docs/ARCHITECTURE.md", "docs/GOVERNANCE.md", "docs/INSTALLATION.md",
    "docs/VERSION_HISTORY.md", "docs/EVOLUTION_AUDIT_V1_TO_V11.md", "docs/ROADMAP.md",
    "docs/CAPABILITY_TRACEABILITY.md", "architecture/capability_traceability.json",
    "scripts/audit_traceability.py", "tests/test_audit_traceability.py", "docs/TRACEABILITY_AUDIT.md",
    "scripts/outcome_engine.py", "tests/test_outcome_engine.py", "architecture/outcome_records.example.json", "docs/OUTCOME_LEARNING.md",
    "scripts/pipeline_engine.py", "tests/test_pipeline_engine.py", "docs/INTEGRATED_PIPELINE.md",
    "scripts/execution_planner.py", "tests/test_execution_planner.py", "architecture/execution_plan.example.json", "docs/EXECUTION_PLANNER.md",
    "scripts/recovery_monitor.py", "tests/test_recovery_monitor.py", "docs/RECOVERY_MONITOR.md",
    "scripts/orchestration_engine.py", "tests/test_orchestration_engine.py", "architecture/mission.example.json", "docs/ORCHESTRATION_ENGINE.md",
    "tests/TEST_PLAN.md", "tests/ACCEPTANCE_CRITERIA.md",
    "tests/BEHAVIORAL_TEST_CASES.json", "tests/BEHAVIORAL_RESULTS_TEMPLATE.json",
    "scripts/evaluate_behavioral_results.py", "tests/test_evaluate_behavioral_results.py",
    "scripts/run_behavioral_tests.py", "tests/test_run_behavioral_tests.py",
    "docs/BEHAVIORAL_RUNNER.md", "docs/INCREMENTAL_BEHAVIORAL_EXECUTION.md",
    "docs/RESOURCE_AWARE_VALIDATION.md", "docs/EVIDENCE_AUDIT.md",
    "scripts/audit_behavioral_evidence.py", "tests/test_audit_behavioral_evidence.py",
    "scripts/evidence_ledger.py", "tests/test_evidence_ledger.py", "docs/EVIDENCE_LEDGER.md",
    "scripts/anchor_evidence_ledger.py", "tests/test_anchor_evidence_ledger.py",
    "docs/EVIDENCE_ANCHORS.md",
    "scripts/audit_run_provenance.py", "tests/test_audit_run_provenance.py",
    "docs/RUN_PROVENANCE_AUDIT.md",
    "scripts/compare_behavioral_versions.py", "tests/test_compare_behavioral_versions.py",
    "scripts/compare_behavioral_matrix.py", "tests/test_compare_behavioral_matrix.py",
    "scripts/prepare_blind_evaluation.py", "scripts/unblind_behavioral_scores.py", "tests/test_blind_behavioral_evaluation.py",
    "scripts/compare_blind_evaluators.py", "tests/test_compare_blind_evaluators.py",
    "scripts/adjudicate_blind_evaluations.py", "tests/test_adjudicate_blind_evaluations.py",
    "docs/VERSION_REGRESSION_AUDIT.md",
    "architecture/capability_map.json", "scripts/audit_architecture.py",
    "tests/test_audit_architecture.py", "docs/ARCHITECTURE_CAPABILITY_AUDIT.md",
    "scripts/audit_project_health.py", "tests/test_audit_project_health.py",
    "scripts/compare_health_reports.py", "tests/test_compare_health_reports.py",
    "scripts/verify_ci_evidence.py", "tests/test_verify_ci_evidence.py", "docs/CI_EVIDENCE_VERIFICATION.md",
    "scripts/collect_ci_evidence.py", "tests/test_collect_ci_evidence.py", "docs/CI_EVIDENCE_COLLECTION.md",
    ".github/workflows/ci-evidence.yml", "tests/test_ci_evidence_workflow.py", "docs/CI_EVIDENCE_AUTOMATION.md",
    "scripts/verify_artifact_attestation.py", "tests/test_verify_artifact_attestation.py", "docs/CI_EVIDENCE_PROVENANCE.md",
    "scripts/build_provenance_record.py", "tests/test_build_provenance_record.py", "docs/CI_PROVENANCE_RECORD.md",
    "scripts/verify_artifact_archives.py", "tests/test_verify_artifact_archives.py", "docs/ARTIFACT_ARCHIVE_VERIFICATION.md",
    "architecture/improvement_proposals.example.json", "scripts/decision_engine.py",
    "tests/test_decision_engine.py", "docs/DECISION_ENGINE.md",
    "architecture/opportunity_diagnostic.example.json", "scripts/opportunity_engine.py",
    "tests/test_opportunity_engine.py", "docs/OPPORTUNITY_DIAGNOSTIC.md", "manifest.json",
]
for name in required:
    path = ROOT / name
    if not path.is_file():
        errors.append(f"Arquivo obrigatório ausente: {name}")
    elif not path.read_text(encoding="utf-8").strip():
        errors.append(f"Arquivo obrigatório vazio: {name}")

try:
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("name") != "evolucao-absoluta":
        errors.append("manifest.json: campo name inesperado")
    if manifest.get("version") != "12.5.0":
        errors.append("manifest.json: versão não corresponde à V12.5.0")
    if manifest.get("default_prompt") != "prompts/EVOLUCAO_ABSOLUTA_V11.md":
        errors.append("manifest.json: default_prompt não aponta para V11")
except (OSError, json.JSONDecodeError) as exc:
    errors.append(f"manifest.json inválido: {exc}")

try:
    trace = json.loads((ROOT / "architecture/capability_traceability.json").read_text(encoding="utf-8"))
    ids = [item.get("capability_id") for item in trace.get("capabilities", [])]
    if len(ids) != 12 or len(set(ids)) != 12:
        errors.append("Matriz de rastreabilidade: esperado 12 IDs únicos")
    if trace.get("global_validation_state") != "behavioral-agent-validation-pending":
        errors.append("Matriz de rastreabilidade: estado global de validação inesperado")
except (OSError, json.JSONDecodeError) as exc:
    errors.append(f"Matriz de rastreabilidade inválida: {exc}")

for filename in ("architecture/improvement_proposals.example.json", "architecture/opportunity_diagnostic.example.json", "architecture/outcome_records.example.json"):
    try:
        payload = json.loads((ROOT / filename).read_text(encoding="utf-8"))
        if payload.get("schema_version") != "1.0":
            errors.append(f"{filename}: schema_version inválido")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{filename} inválido: {exc}")

if errors:
    print("FALHA — verificações estáticas:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)
print(f"OK — {len(required)} arquivos obrigatórios, manifesto e exemplos dos motores.")
import subprocess
audit = subprocess.run([sys.executable, str(ROOT / "scripts/audit_traceability.py")], capture_output=True, text=True)
if audit.returncode:
    print(audit.stdout)
    print(audit.stderr, file=sys.stderr)
    sys.exit(audit.returncode)
print("OK — auditoria cruzada de rastreabilidade aprovada.")
print("Observação: verificações estáticas não validam comportamento real do agente.")
