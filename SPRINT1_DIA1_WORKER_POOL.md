# 🏗️ SPRINT 1 - DÍA 1-2: Diseño de Cola de Tareas Asíncrona

**Estado:** 🟢 EN PROGRESO  
**Fecha:** 26 de Mayo, 2024  
**Sprint:** 1 (Arquitectura Distribuida)  
**Días:** 1-2 de 10  
**Responsable:** Architect Agent + Backend Agent

---

## 📋 OBJETIVO DEL DÍA

Diseñar la arquitectura completa del sistema de cola de tareas asíncrona con workers múltiples para procesamiento distribuido de transcripciones.

### **Entregables Esperados:**
1. Documento de arquitectura (este archivo)
2. Diagrama de flujo del DAG de procesamiento
3. Especificación de interfaces y contratos
4. Plan de implementación detallado

---

## 🎯 REQUERIMIENTOS TÉCNICOS

### **Requerimiento Funcional 1: Procesamiento Paralelo**
- **Descripción:** El sistema debe poder procesar múltiples transcripciones simultáneamente usando un pool de workers.
- **Criterio de Aceptación:** Procesar 100 archivos en <10 minutos con 4 workers.
- **Prioridad:** CRÍTICA

### **Requerimiento Funcional 2: Cola Prioritizada**
- **Descripción:** Las tareas deben tener niveles de prioridad (Alta, Media, Baja) que determinen el orden de procesamiento.
- **Criterio de Aceptación:** Tareas de prioridad alta se procesan antes que las de prioridad baja, incluso si llegaron después.
- **Prioridad:** ALTA

### **Requerimiento Funcional 3: Throttling Inteligente**
- **Descripción:** El sistema debe regular automáticamente la velocidad de procesamiento para evitar bloqueos de API de YouTube.
- **Criterio de Aceptación:** Máximo 60 requests por minuto, con backoff exponencial ante error 429.
- **Prioridad:** CRÍTICA

### **Requerimiento No Funcional 1: No Bloqueo de UI**
- **Descripción:** La interfaz gráfica debe permanecer responsiva durante el procesamiento masivo.
- **Criterio de Aceptación:** FPS >30 en UI mientras se procesan 1000 items en background.
- **Prioridad:** CRÍTICA

### **Requerimiento No Funcional 2: Persistencia de Estado**
- **Descripción:** El estado de la cola debe persistir para permitir reanudación tras cierre inesperado.
- **Criterio de Aceptación:** Tras cerrar y abrir la app, la cola se restaura exactamente como estaba.
- **Prioridad:** ALTA

---

## 🏛️ ARQUITECTURA PROPUESTA

### **Componentes Principales**

```
┌─────────────────────────────────────────────────────────────┐
│                     CAPA DE PRESENTACIÓN                     │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │ GUI Elite   │  │ CLI Elite    │  │ Headless Service │   │
│  └──────┬──────┘  └──────┬───────┘  └────────┬─────────┘   │
└─────────┼────────────────┼───────────────────┼─────────────┘
          │                │                   │
          └────────────────┴───────────────────┘
                           │
                    ┌──────▼──────┐
                    │  Task Queue │  ← Priority Queue (heapq)
                    │   Manager   │
                    └──────┬──────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
   ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
   │   Worker    │  │   Worker    │  │   Worker    │
   │     #1      │  │     #2      │  │     #N      │
   │  (Thread)   │  │  (Thread)   │  │  (Thread)   │
   └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
          │                │                │
          └────────────────┼────────────────┘
                           │
                    ┌──────▼──────┐
                    │   Service   │
                    │   Layer     │
                    │ (Transcribe,│
                    │  KB, GEM)   │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │   Data      │
                    │   Layer     │
                    │  (SQLite,   │
                    │   Files)    │
                    └─────────────┘
```

### **Flujo de Datos (DAG)**

```
[Task Submission] 
       │
       ▼
┌──────────────────┐
│ Validación de    │
│ Pre-condiciones  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Asignación de    │
│ Prioridad        │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐     ┌──────────────────┐
│   Priority Queue │◄────│ Throttle Monitor │
└────────┬─────────┘     └──────────────────┘
         │
         ▼
┌──────────────────┐
│  Worker Pool     │
│  (N threads)     │
└────────┬─────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌───────┐ ┌──────────┐
│ Éxito │ │  Error   │
└───┬───┘ └────┬─────┘
    │          │
    ▼          ▼
┌────────┐ ┌──────────┐
│ Commit │ │  Retry   │
│  a KB  │ │ o Fail  │
└────────┘ └──────────┘
```

---

## 🔧 ESPECIFICACIÓN DE INTERFACES

### **Interfaz 1: ITask**

```python
from abc import ABC, abstractmethod
from enum import Enum
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Any, Dict

class TaskPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"
    CANCELLED = "cancelled"

@dataclass
class TaskMetadata:
    task_id: str
    created_at: datetime
    priority: TaskPriority
    status: TaskStatus
    retry_count: int = 0
    max_retries: int = 3
    error_message: Optional[str] = None
    completed_at: Optional[datetime] = None
    progress: float = 0.0  # 0.0 a 100.0
    metadata: Dict[str, Any] = None

class ITask(ABC):
    @abstractmethod
    def execute(self) -> Any:
        """Ejecuta la tarea y retorna el resultado"""
        pass
    
    @abstractmethod
    def validate(self) -> bool:
        """Valida pre-condiciones antes de ejecutar"""
        pass
    
    @abstractmethod
    def rollback(self) -> None:
        """Revierte cambios en caso de fallo"""
        pass
    
    @abstractmethod
    def get_metadata(self) -> TaskMetadata:
        """Retorna metadatos de la tarea"""
        pass
```

### **Interfaz 2: IWorker**

```python
from queue import Queue
from threading import Event

class IWorker(ABC):
    @abstractmethod
    def start(self) -> None:
        """Inicia el worker"""
        pass
    
    @abstractmethod
    def stop(self) -> None:
        """Detiene el worker gracefulmente"""
        pass
    
    @abstractmethod
    def pause(self) -> None:
        """Pausa temporalmente el procesamiento"""
        pass
    
    @abstractmethod
    def resume(self) -> None:
        """Reanuda el procesamiento"""
        pass
    
    @abstractmethod
    def is_alive(self) -> bool:
        """Verifica si el worker está activo"""
        pass
    
    @abstractmethod
    def get_current_task(self) -> Optional[ITask]:
        """Retorna la tarea en ejecución actual"""
        pass
```

### **Interfaz 3: IQueueManager**

```python
from typing import List, Optional
from uuid import UUID

class IQueueManager(ABC):
    @abstractmethod
    def submit_task(self, task: ITask, priority: TaskPriority = TaskPriority.MEDIUM) -> str:
        """Envía una tarea a la cola y retorna su ID"""
        pass
    
    @abstractmethod
    def cancel_task(self, task_id: str) -> bool:
        """Cancela una tarea pendiente o en ejecución"""
        pass
    
    @abstractmethod
    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """Obtiene el estado de una tarea"""
        pass
    
    @abstractmethod
    def get_all_tasks(self, status_filter: Optional[TaskStatus] = None) -> List[ITask]:
        """Lista todas las tareas, opcionalmente filtradas por estado"""
        pass
    
    @abstractmethod
    def clear_completed_tasks(self, older_than: Optional[datetime] = None) -> int:
        """Limpia tareas completadas, opcionalmente las más antiguas que una fecha"""
        pass
    
    @abstractmethod
    def save_state(self) -> None:
        """Persiste el estado actual de la cola"""
        pass
    
    @abstractmethod
    def restore_state(self) -> None:
        """Restaura el estado de la cola desde persistencia"""
        pass
    
    @abstractmethod
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estadísticas de la cola"""
        pass
```

---

## 📊 ESTRATEGIA DE IMPLEMENTACIÓN

### **Fase 1: Núcleo (Días 3-4)**

**Archivo:** `app/core/distributed_worker_pool.py`

```python
# Estructura base del módulo
"""
distributed_worker_pool.py
==========================
Pool de workers asíncronos para procesamiento distribuido de transcripciones.

Características:
- Pool configurable de threads (default: 4 workers)
- Cola prioritaria con heapq
- Throttling inteligente con backoff exponencial
- Persistencia de estado en SQLite
- Callbacks para progreso y completado

Uso:
    pool = WorkerPool(max_workers=4)
    pool.start()
    
    task_id = pool.submit_task(
        TranscriptionTask(file_path="video.txt"),
        priority=TaskPriority.HIGH
    )
    
    pool.stop()
"""

# Clases principales a implementar:
# 1. TaskMetadata (dataclass)
# 2. BaseTask (implementación concreta de ITask)
# 3. Worker (implementación concreta de IWorker)
# 4. QueueManager (implementación concreta de IQueueManager)
# 5. WorkerPool (orquestador principal)
# 6. ThrottleController (regulador de tasa)
```

### **Fase 2: Integración con Transcripción (Día 5)**

**Archivo:** `app/services/transcription_service_elite.py` (actualización)

```python
# Cambios requeridos:
# 1. Extraer lógica de transcripción a TranscriptionTask
# 2. Implementar método execute() que llame al servicio existente
# 3. Agregar callbacks de progreso
# 4. Manejo de errores con retry automático

class TranscriptionTask(BaseTask):
    def __init__(self, file_path: str, output_dir: str, config: dict):
        self.file_path = file_path
        self.output_dir = output_dir
        self.config = config
        super().__init__()
    
    def execute(self) -> Dict[str, Any]:
        # Llamar a lógica existente de transcripción
        result = transcription_service.transcribe_file(
            self.file_path,
            self.output_dir,
            self.config,
            progress_callback=self.update_progress
        )
        return result
```

### **Fase 3: Throttling (Días 8-9)**

**Archivo:** `app/core/throttle_controller.py`

```python
# Estrategia de throttling:
# 1. Token bucket algorithm para rate limiting
# 2. Backoff exponencial con jitter ante errores 429
# 3. Monitoreo de headers de respuesta de YouTube
# 4. Ajuste dinámico según comportamiento de la API

class ThrottleController:
    def __init__(self, max_requests_per_minute: int = 60):
        self.max_rpm = max_requests_per_minute
        self.tokens = max_requests_per_minute
        self.last_refill = time.time()
        self.backoff_multiplier = 1.0
    
    async def acquire(self) -> bool:
        # Implementar token bucket
        pass
    
    def handle_rate_limit_error(self):
        # Implementar backoff exponencial
        self.backoff_multiplier *= 2
        wait_time = min(300, self.backoff_multiplier * random.uniform(1, 3))
        time.sleep(wait_time)
```

---

## 🧪 PLAN DE TESTING

### **Tests Unitarios**

```python
# test_distributed_worker_pool.py

class TestWorkerPool:
    def test_submit_task_returns_uuid(self):
        pool = WorkerPool(max_workers=2)
        task_id = pool.submit_task(MockTask())
        assert isinstance(task_id, str)
        assert len(task_id) == 36  # UUID format
    
    def test_priority_ordering(self):
        pool = WorkerPool(max_workers=1)
        low_id = pool.submit_task(MockTask(), TaskPriority.LOW)
        high_id = pool.submit_task(MockTask(), TaskPriority.HIGH)
        
        # High priority should execute first
        results = pool.get_execution_order()
        assert results[0] == high_id
    
    def test_throttle_rate_limiting(self):
        pool = WorkerPool(max_workers=4, max_rpm=10)
        # Submit 20 tasks rapidly
        for _ in range(20):
            pool.submit_task(MockTask())
        
        # Should not exceed 10 requests per minute
        assert pool.get_request_rate() <= 10
```

### **Tests de Integración**

```python
# test_transcription_integration.py

class TestTranscriptionIntegration:
    def test_process_100_files_under_10_minutes(self):
        pool = WorkerPool(max_workers=4)
        pool.start()
        
        start_time = time.time()
        for i in range(100):
            pool.submit_task(
                TranscriptionTask(f"test_file_{i}.txt"),
                priority=TaskPriority.MEDIUM
            )
        
        pool.wait_for_completion(timeout=600)  # 10 minutes
        elapsed = time.time() - start_time
        
        assert elapsed < 600
        assert pool.get_completed_count() == 100
```

### **Tests de Carga**

```python
# test_load_stress.py

class TestLoadStress:
    def test_1000_items_ui_responsiveness(self):
        # Start processing 1000 items
        pool = WorkerPool(max_workers=8)
        pool.start()
        
        for i in range(1000):
            pool.submit_task(MockTask())
        
        # Measure UI frame rate while processing
        fps_samples = []
        for _ in range(60):  # Sample for 60 seconds
            fps = measure_ui_fps()
            fps_samples.append(fps)
            time.sleep(1)
        
        # UI should remain responsive (>30 FPS average)
        assert sum(fps_samples) / len(fps_samples) > 30
```

---

## 📈 MÉTRICAS DE ÉXITO DEL SPRINT 1

| Métrica | Target | Medición |
|---------|--------|----------|
| Throughput (archivos/min) | ≥10 | Tests de carga |
| Latencia de cola (ms) | <100 | Profiling |
| UI FPS durante procesamiento | >30 | Medición manual |
| Cobertura de tests | ≥90% | pytest --cov |
| Cero bloqueos de API | 0 | Logs de throttling |

---

## ⚠️ RIESGOS Y MITIGACIONES

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Race conditions en cola | Media | Alto | Usar locks y colas thread-safe |
| Memory leak en threads | Baja | Alto | Garbage collection explícito |
| Throttling muy agresivo | Media | Medio | Ajuste dinámico basado en respuestas |
| Persistencia corrupta | Baja | Alto | Checksums y backups automáticos |

---

## 📝 NOTAS DE IMPLEMENTACIÓN

### **Decisiones de Diseño**

1. **Threads vs AsyncIO:** Se usa threading por compatibilidad con código síncrono existente.
2. **SQLite para persistencia:** Ligero, embebido, sin dependencias externas.
3. **Heapq para priority queue:** Eficiente O(log n) para inserciones y extracciones.
4. **UUIDs para task IDs:** Únicos globalmente, fáciles de generar y rastrear.

### **Deudas Técnicas Conocidas**

1. **No hay soporte para distribución en múltiples máquinas** (fuera de scope v3.9.0).
2. **Los workers no son hot-reloadables** (requieren reinicio para cambiar configuración).
3. **No hay métricas en tiempo real expuestas vía API** (solo logs internos).

---

## ✅ CHECKLIST DE COMPLETUD (DÍAS 1-2)

- [x] Documento de arquitectura creado
- [ ] Diagramas de flujo validados por Architect Agent
- [ ] Interfaces revisadas por Security Agent
- [ ] Plan de testing aprobado por QA Agent
- [ ] Dependencias identificadas y documentadas
- [ ] Riesgos evaluados y mitigaciones definidas
- [ ] Lista para inicio de implementación (Día 3)

---

**Próximo Hito:** Día 3 - Implementación de `distributed_worker_pool.py`  
**Responsable Siguiente Fase:** Backend Agent  
**Fecha Límite Sprint 1:** 5 de Junio, 2024
