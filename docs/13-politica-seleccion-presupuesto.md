# Selección, presupuesto real y comparabilidad A/B/A+B

## Selección antes de ver resultados de programas C2

1. Fijar commit de PrepBench `clarified` y enumerar todos los casos inspeccionados con ID único (PRE-03).
2. Aplicar filtro técnico por contrato, ejecución sobre entradas reemplazables y referencia independiente. Conservar excluidos y causas; la exclusión por inaplicabilidad de MR se informa aparte.
3. Validar MRs por tarea usando C0 y casos frontera; calcular el subconjunto *cubierto* sin generar ni observar C2.
4. Congelar **antes de C2** la regla de selección del piloto: ordenar candidatos por `(estrato_operacion, identificador_de_caso)`; usar una semilla documentada para sorteo dentro de estratos, escoger hasta dos tareas iniciales de operaciones distintas y hasta dos adicionales de estratos diferentes cuando estén disponibles. Guardar cola de reservas íntegra.
5. Si el corpus no permite estratos distintos, registrar la restricción en vez de inventar variedad. Cualquier reemplazo usa el siguiente candidato predefinido **por inelegibilidad o fallo técnico anterior al veredicto**, nunca por baja detección.
6. No llamar «aleatoria representativa» a la muestra P1 de conveniencia: el criterio es diversidad/factibilidad. P1 no se reutiliza como confirmatorio.

## Banco de entradas y estrategia de selección

- Construir desde el contrato y la referencia C0 un inventario común de entradas y perturbaciones admisibles; generar casos **antes** de correr A/B/AB y separar conjuntos de validación, selección piloto y adjudicación.
- A no recibe solo ejemplos fáciles. El banco de A incluye entradas originales y variaciones pertinentes del mismo dominio; sus salidas esperadas son revisadas independientemente.
- Para B se eligen MRs por dominio validado, cobertura y cola estable; no por detección observada. Para A+B se eligen ensayos de A y B a partir de las mismas reglas de priorización. El plan debe permitir auditar similitud de distribución, sin reclamar equivalencia perfecta de dificultad.
- Seeds, versiones MR, hashes de entradas, orden de pruebas, política de reserva y generación se congelan en un `ExperimentPlan`. Nunca usar la salida de un SUT defectuoso para escoger la siguiente prueba primaria.

## Presupuesto de invocaciones

**La unidad de costo es cada invocación SUT ejecutada o intentada, no cada MR.**

- A: una invocación por entrada con oráculo exacto, `E_A=E`.
- B: suma de costos de MRs seleccionadas `Σ c(mr_i)=E`; la MR-02 usualmente consume 3 invocaciones (original + 2 particiones), no 2, salvo un protocolo explícito de caché.
- A+B: `n_ejemplos + Σ c(mr_i) = E`; como política inicial de mezcla, reservar aproximadamente la mitad de E a cada modalidad, admitiendo solo combinaciones exactas de enteros predefinidas. **No rellenar llamadas con entradas ficticias o pruebas sin función.**
- Para la comparación primaria P1 no compartir caché entre brazos ni descontar invocaciones realmente ejecutadas dentro de un brazo. Fijar criterio de reintento: sin reintentos automáticos durante A/B/AB; una falla cuenta como invocación consumida, invalida el ensayo asociado y activa el estado técnico correspondiente.
- Si el plan no puede asignar E igual dentro de las mismas restricciones, bajar o cambiar E **antes de ejecutar cualquier brazo para ese SUT**, en una revisión de factibilidad basada en costos de MR, no en veredictos. Si el ajuste ya no está permitido, marcar `INCOMPARABLE` y reportar cobertura.
- Por defecto E=8 es una cifra de ejemplo para P1, **no número confirmado**. No exigir a una MR de 3 llamados que «cueste 2» para que quepa.

## Resultados y denominadores

- Incluir en la población de flujo todas las tareas inspeccionadas, todos los intentos C2 previstos, elegibles, excluidos, conformes, defectuosos e indeterminados.
- D_s de sensibilidad requiere **SUT positivo confirmado y tres brazos completos comparables**; informar cada exclusión (ausencia de MR, fallo técnico, falta de adjudicación) como sesgo de cobertura potencial.
- Si un brazo se detuvo por un error técnico, no convertir su ausencia de detección en FN por defecto. La unidad se declara incompleta para contraste pareado y se conserva en informe de fallos.
- Registrar antes del confirmatorio política de faltantes, contrastes, estimador, n, magnitud de interés, inferencia agrupada por tarea y semilla. P1 es descriptivo.

## Pruebas de escritorio obligatorias (sin llamar a Gemini)

1. A con 8 ejemplos consume 8.
2. B con relaciones de costo 2+3+3 consume 8; con solo costos 3+3 no completa 8: se rechaza el plan o ajusta E antes de la corrida.
3. A+B con 4 ejemplos + dos MRs de costo 2 consume 8.
4. Para una MR-02 verificar tres invocaciones, incluso si una terminó en error. Si el programa aborta, el estado de la comparación es incompleto y debe registrarse.
5. Reordenar candidatos no puede modificar el plan después del hash de congelamiento.
