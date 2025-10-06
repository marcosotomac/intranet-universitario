# 📚 MS2 - Gestión de Cursos y Matrículas

Microservicio desarrollado con **Spring Boot** y **PostgreSQL** para la gestión completa del sistema académico universitario.

## 🏗️ Arquitectura

- **Framework**: Spring Boot 3.x
- **Base de Datos**: PostgreSQL 15
- **ORM**: JPA/Hibernate
- **Puerto**: 8002
- **Documentación**: http://localhost:8002/swagger-ui.html

## 📊 Modelo de Datos

### Entidad: Curso

```java
@Entity
public class Curso {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(unique = true)
    private String codigo;

    private String nombre;
    private String descripcion;
    private Integer creditos;
    private String facultad;
    private String escuela;
}
```

### Entidad: Seccion

```java
@Entity
public class Seccion {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne
    private Curso curso;

    private String codigo;
    private Integer cupo;
    private String horario;
    private String aula;
    private String periodo;
}
```

### Entidad: Matricula

```java
@Entity
public class Matricula {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private Long estudianteId; // Referencia a MS1

    @ManyToOne
    private Curso curso;

    @ManyToOne
    private Seccion seccion;

    private LocalDateTime fechaMatricula;
    private String estado; // ACTIVA, RETIRADA, COMPLETADA
}
```

### Entidad: Nota

```java
@Entity
public class Nota {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne
    private Matricula matricula;

    private String tipoEvaluacion;
    private Double calificacion;
    private Double peso;
    private LocalDateTime fechaEvaluacion;
}
```

## 🔌 Endpoints API

### Cursos

- `GET /cursos` - Listar todos los cursos
- `GET /cursos/{id}` - Obtener curso por ID
- `POST /cursos` - Crear nuevo curso
- `PUT /cursos/{id}` - Actualizar curso
- `DELETE /cursos/{id}` - Eliminar curso
- `GET /cursos/codigo/{codigo}` - Buscar por código
- `GET /cursos/facultad/{facultad}` - Listar por facultad

### Secciones

- `GET /secciones` - Listar todas las secciones
- `GET /secciones/{id}` - Obtener sección por ID
- `POST /secciones` - Crear nueva sección
- `GET /secciones/curso/{cursoId}` - Secciones de un curso

### Matrículas

- `GET /matriculas` - Listar todas las matrículas
- `GET /matriculas/{id}` - Obtener matrícula por ID
- `POST /matriculas` - Crear nueva matrícula
- `PUT /matriculas/{id}` - Actualizar matrícula
- `GET /matriculas/estudiante/{estudianteId}` - Matrículas de un estudiante
- `GET /matriculas/curso/{cursoId}` - Matrículas de un curso

### Notas

- `GET /notas` - Listar todas las notas
- `POST /notas` - Registrar nueva nota
- `GET /notas/matricula/{matriculaId}` - Notas de una matrícula
- `GET /notas/estudiante/{estudianteId}` - Notas de un estudiante

### Health Check

- `GET /health` - Estado del servicio

## 🚀 Instalación y Ejecución

### Con Docker (Recomendado)

```bash
# Desde el directorio raíz del proyecto
docker-compose up ms2-cursos
```

### Desarrollo Local

```bash
# Compilar proyecto
./mvnw clean compile

# Ejecutar tests
./mvnw test

# Ejecutar aplicación
./mvnw spring-boot:run
```

## 📝 Configuración

### application.yml

```yaml
spring:
  datasource:
    url: jdbc:postgresql://postgres:5432/cursos_db
    username: postgres
    password: password

  jpa:
    hibernate:
      ddl-auto: create-drop
    show-sql: true

server:
  port: 8002

ms1:
  url: http://ms1-usuarios:8001
```

### Variables de Entorno

```bash
SPRING_DATASOURCE_URL=jdbc:postgresql://postgres:5432/cursos_db
SPRING_DATASOURCE_USERNAME=postgres
SPRING_DATASOURCE_PASSWORD=password
MS1_URL=http://ms1-usuarios:8001
```

## 🌱 Datos de Prueba

El servicio incluye datos iniciales:

### Cursos de Ejemplo

- Matemática I (MAT101) - 4 créditos
- Programación I (PRG101) - 4 créditos
- Física I (FIS101) - 4 créditos
- Química General (QUI101) - 3 créditos
- Inglés I (ING101) - 2 créditos

### Secciones por Curso

- Múltiples secciones con diferentes horarios
- Cupos limitados por sección
- Asignación de aulas

## 🔄 Integración con MS1

El servicio valida estudiantes contra MS1:

```java
@Service
public class UsuarioService {

    @Value("${ms1.url}")
    private String ms1Url;

    public boolean validarEstudiante(Long estudianteId) {
        RestTemplate restTemplate = new RestTemplate();
        String url = ms1Url + "/usuarios/" + estudianteId;

        try {
            ResponseEntity<Usuario> response = restTemplate.getForEntity(url, Usuario.class);
            return response.getStatusCode() == HttpStatus.OK;
        } catch (Exception e) {
            return false;
        }
    }
}
```

## 🧪 Testing

```bash
# Tests unitarios
./mvnw test

# Tests de integración
./mvnw test -Dtest=*IntegrationTest

# Generar reporte de cobertura
./mvnw jacoco:report
```

## 📋 Ejemplos de Uso

### Crear Curso

```bash
curl -X POST "http://localhost:8002/cursos" \
     -H "Content-Type: application/json" \
     -d '{
       "codigo": "MAT101",
       "nombre": "Matemática I",
       "descripcion": "Curso introductorio de matemáticas",
       "creditos": 4,
       "facultad": "Ingeniería",
       "escuela": "Sistemas"
     }'
```

### Matricular Estudiante

```bash
curl -X POST "http://localhost:8002/matriculas" \
     -H "Content-Type: application/json" \
     -d '{
       "estudianteId": 1,
       "cursoId": 1,
       "seccionId": 1,
       "estado": "ACTIVA"
     }'
```

### Registrar Nota

```bash
curl -X POST "http://localhost:8002/notas" \
     -H "Content-Type: application/json" \
     -d '{
       "matriculaId": 1,
       "tipoEvaluacion": "PARCIAL",
       "calificacion": 16.5,
       "peso": 0.3
     }'
```

## 📊 Métricas Académicas

El servicio proporciona métricas para analytics:

- Total de cursos por facultad
- Matrículas por período
- Promedio de notas por curso
- Tasa de aprobación
- Cursos más populares

## 🔒 Validaciones de Negocio

- **Matrícula**: Verificar cupo disponible
- **Prerrequisitos**: Validar cursos previos
- **Conflictos de horario**: Evitar solapamientos
- **Límite de créditos**: Por semestre académico

## 🚨 Manejo de Errores

```java
@ControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(CupoCompleteException.class)
    public ResponseEntity<String> handleCupoCompleto(CupoCompleteException e) {
        return ResponseEntity.badRequest().body("Cupo completo para esta sección");
    }

    @ExceptionHandler(EstudianteNoEncontradoException.class)
    public ResponseEntity<String> handleEstudianteNoEncontrado(EstudianteNoEncontradoException e) {
        return ResponseEntity.notFound().build();
    }
}
```

## 📈 Monitoreo

- **Actuator**: Endpoints de monitoreo de Spring Boot
- **Health Check**: `/actuator/health`
- **Métricas**: `/actuator/metrics`
- **Info**: `/actuator/info`

## 🔧 Mantenimiento

### Backup de Base de Datos

```bash
docker exec postgres pg_dump -U postgres cursos_db > backup.sql
```

### Logs

```bash
docker logs ms2-cursos -f
```

### Migraciones

Las migraciones se manejan automáticamente con Hibernate DDL.

---

**Desarrollado para el Sistema de Intranet Universitario**
