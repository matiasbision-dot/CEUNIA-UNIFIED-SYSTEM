# CEUNIA Ω | MetaCode–Runtime CER Bridge v1

## Qué consolida
- MetaCode Ω valida la estructura de los informes, calcula las métricas declaradas y asigna un grado de evidencia sin elevar resultados reportados a validación independiente.
- El puente genera el bundle CER y lo persiste como artefacto direccionado por contenido: nombre de archivo basado en bundle_sha256.
- El runtime local aporta una fotografía separada de salud y métricas operativas. Esa fotografía no se incorpora al hash CER ni se presenta como evidencia científica.

## Uso local

    from core.runtime import CEUNIAEngine
    from ceunia.metacode.integration import consolidate_evidence

    runtime = CEUNIAEngine("data/ceunia_runtime.sqlite3")
    result = consolidate_evidence(
        reports,
        "artifacts/cer",
        code_version="COMMIT_SHA",
        environment="python-3.x",
        runtime=runtime,
    )
    print(result)

## Garantías y límites
- Escritura atómica del artefacto; si el hash ya existe, se conserva el original y se verifica su integridad.
- Los informes inválidos no generan artefactos.
- El hash identifica el contenido serializado, no demuestra la verdad de los datos ni su autoría.
- La salud del runtime no equivale a validación del experimento.
- No se ejecutan modelos externos, operaciones financieras, pagos ni acciones externas.
- Punto Albedrío y la autorización humana mantienen sus límites actuales.
- La integración no activa servicios de producción ni requiere credenciales externas.

## Pruebas

    python -m unittest tests.test_metacode_evolution tests.test_metacode_integration -v
    python -m unittest discover -s tests -v
