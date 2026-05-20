# 💾 Persistencia de Punteros de Descarga (P2)

## Funcionalidad
Guarda el byte-offset exacto en archivos .part para garantizar reanudación bit-perfect.

## Casos de Uso

### Principiante
**Escenario**: Descarga un curso de 50 videos, se corta la luz, quiere reanudar desde donde quedó.

**Solución**: El sistema guarda automáticamente el offset. Al reconectar, reanuda exactamente donde estaba.

### Intermedio  
**Escenario**: Descargas de larga duración que pueden durar días.

**Solución**: Persistencia survive reinicios del sistema. El puntero se guarda en JSON.

### Avanzado
**Escenario**: Descargas de 10GB+ que necesitan resumirse exactamente.

**Solución**: El sistema verifica integridad del archivo .part antes de reanudar.

### Corporate
**Escenario**: Múltiples operadores usando el mismo sistema con pausas frecuentes.

**Solución**: Tracking por video_id con metadata de operador para auditoría.

---

# 🧠 Limpieza de Memoria RAM (P3)

## Funcionalidad
Vacia buffers de red y punteros de memoria al pausar descargas.

## Casos de Uso

### Principiante
**Escenario**: Tiene múltiples descargas y la PC se vuelve lenta.

**Solución**: Al pausar, la memoria se libera automáticamente.

### Intermedio
**Escenario**: Necesita usar la PC para otras tareas mientras tiene descargas pausadas.

**Solución**: El flush de RAM permite liberar recursos para otras aplicaciones.

---

# 🎬 Gestor de Señales FFmpeg (P4)

## Funcionalidad
Envía señales de terminación controlada a procesos de conversión de video.

## Casos de Uso

### Principiante
**Escenario**: Convierte videos y necesita cancelar a mitad de proceso.

**Solución**: SIGTERM limpio evita archivos corruptos.

### Corporate
**Escenario**: Múltiples conversiones simultáneas que necesitan terminación ordenada.

**Solución**: Gestión centralizada de procesos hijos.

---

# 📋 Snapshot de Estado de Cola (P5)

## Funcionalidad
Guarda índice actual, metadatos y progreso de la cola en JSON.

## Casos de Uso

### Principiante
**Escenario**: Cierra la app accidentalmente y quiere recuperar la cola.

**Solución**: El snapshot permite restaurar exactamente el estado.

### Intermedio
**Escenario**: Quiere continuar descargas mañana desde el mismo punto.

**Solución**: Persistencia entre sesiones de la aplicación.

### Corporate
**Escenario**: Recuperación ante fallos del sistema con múltiples operadores.

**Solución**: Checkpoints permiten recuperación precisa.

---

# 🔐 Bloqueo Dinámico de UI (P6)

## Funcionalidad
Deshabilita controles conflictivos durante transiciones de estado.

## Casos de Uso

### Principiante
**Escenario**: Evita hacer clic en "Iniciar" mientras ya está corriendo.

**Solución**: El botón se bloquea automáticamente durante ejecución.

### Avanzado
**Escenario**: Transiciones complejas entre estados (pausado/ejecutando/detenido).

**Solución**: Reglas configurables para cada estado.

---

# 📁 Monitor de Integridad de Archivos (P7)

## Funcionalidad
Verifica que archivos .part no sean modificados por otros procesos.

## Casos de Uso

### Principiante
**Escenario**: Otro programa elimina archivos temporales.

**Solución**: Alerta inmediata si se detecta modificación no autorizada.

### Corporate
**Escenario**: Ambientes multiusuario donde archivos pueden ser accedidos.

**Solución**: Validación continua con hash SHA-256.

---

# 🎯 Parking de Hilos (P8)

## Funcionalidad
Suspensión real de hilos en lugar de bucles de espera pasiva.

## Casos de Uso

### Principiante
**Escenario**: CPU al 100% cuando las descargas están "pausadas".

**Solución**: Parking real reduce CPU a niveles basales.

### Intermedio
**Escenario**: Servidor con múltiples workers que necesitan descansar.

**Solución**: Thread parking minimiza overhead del SO.

---

# ⏱️ Time-stamping de Pausa (P9)

## Funcionalidad
Registra duración de pausa para métricas de eficiencia operativa.

## Casos de Uso

### Intermedio
**Escenario**: Quiere saber cuánto tiempo total ha estado en pausa vs. activo.

**Solución**: Métricas detalladas de tiempo de operación.

### Corporate
**Escenario**: Reportes de SLA con uptime/downtime preciso.

**Solución**: Timestamps precisos para auditorías.

---

# 🍪 Re-validación de Cookies (P10)

## Funcionalidad
Verifica tokens de sesión de YouTube después de pausas >1 hora.

## Casos de Uso

### Principiante
**Escenario**: Pausa la descarga por la noche, al día siguiente reanuda.

**Solución**: Cookies se revalidan automáticamente.

### Intermedio
**Escenario**: Sesiones largas que pueden expirar durante la noche.

**Solución**: Refresh automático de cookies vencidas.

---

**Estado**: 10/10 módulos sin IA implementados  
**Siguiente**: Módulos IA (PA1-PA20) o GitHub