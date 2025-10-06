# 📖 MS3 - Sistema de Biblioteca

Microservicio desarrollado con **Node.js/Express** y **MongoDB** para la gestión completa del sistema de biblioteca universitaria.

## 🏗️ Arquitectura

- **Framework**: Node.js + Express.js
- **Base de Datos**: MongoDB 7.0
- **ODM**: Mongoose
- **Puerto**: 8003
- **Documentación**: http://localhost:8003/api-docs

## 📊 Modelo de Datos

### Colección: libros

```javascript
const libroSchema = new Schema({
  titulo: { type: String, required: true },
  autor: { type: String, required: true },
  isbn: { type: String, unique: true, required: true },
  anio: { type: Number, required: true },
  editorial: { type: String, required: true },
  categoria: { type: String, required: true },
  ubicacion: { type: String },
  disponible: { type: Boolean, default: true },
  fechaIngreso: { type: Date, default: Date.now },
  descripcion: { type: String },
  portada: { type: String }, // URL de la imagen
});
```

### Colección: prestamos

```javascript
const prestamoSchema = new Schema({
  usuarioId: { type: Number, required: true }, // Referencia a MS1
  libroId: { type: Schema.Types.ObjectId, ref: "Libro", required: true },
  fechaPrestamo: { type: Date, default: Date.now },
  fechaDevolucion: { type: Date, required: true },
  fechaDevolucionReal: { type: Date },
  estado: {
    type: String,
    enum: ["activo", "devuelto", "vencido", "renovado"],
    default: "activo",
  },
  observaciones: { type: String },
});
```

### Colección: deudas

```javascript
const deudaSchema = new Schema({
  usuarioId: { type: Number, required: true },
  prestamoId: { type: Schema.Types.ObjectId, ref: "Prestamo", required: true },
  monto: { type: Number, required: true },
  concepto: { type: String, required: true },
  fechaGeneracion: { type: Date, default: Date.now },
  fechaPago: { type: Date },
  estado: {
    type: String,
    enum: ["pendiente", "pagada", "condonada"],
    default: "pendiente",
  },
});
```

## 🔌 Endpoints API

### Libros

- `GET /libros` - Listar todos los libros
- `GET /libros/:id` - Obtener libro por ID
- `POST /libros` - Agregar nuevo libro
- `PUT /libros/:id` - Actualizar libro
- `DELETE /libros/:id` - Eliminar libro
- `GET /libros/buscar` - Búsqueda avanzada
- `GET /libros/categoria/:categoria` - Libros por categoría
- `GET /libros/autor/:autor` - Libros por autor
- `GET /libros/disponibles` - Solo libros disponibles

### Préstamos

- `GET /prestamos` - Listar todos los préstamos
- `GET /prestamos/:id` - Obtener préstamo por ID
- `POST /prestamos` - Crear nuevo préstamo
- `PUT /prestamos/:id` - Actualizar préstamo
- `GET /prestamos/usuario/:usuarioId` - Préstamos de un usuario
- `GET /prestamos/activos` - Préstamos activos
- `GET /prestamos/vencidos` - Préstamos vencidos
- `POST /prestamos/:id/devolver` - Devolver libro
- `POST /prestamos/:id/renovar` - Renovar préstamo

### Deudas

- `GET /deudas` - Listar todas las deudas
- `GET /deudas/usuario/:usuarioId` - Deudas de un usuario
- `POST /deudas/:id/pagar` - Registrar pago
- `GET /deudas/pendientes` - Solo deudas pendientes

### Estadísticas

- `GET /estadisticas/general` - Estadísticas generales
- `GET /estadisticas/categorias` - Libros por categoría
- `GET /estadisticas/prestamos` - Estadísticas de préstamos

### Health Check

- `GET /health` - Estado del servicio

## 🚀 Instalación y Ejecución

### Con Docker (Recomendado)

```bash
# Desde el directorio raíz del proyecto
docker-compose up ms3-biblioteca
```

### Desarrollo Local

```bash
# Instalar dependencias
npm install

# Ejecutar en modo desarrollo
npm run dev

# Ejecutar en producción
npm start
```

## 📝 Configuración

### Variables de Entorno

```bash
MONGO_URI=mongodb://mongo:27017/biblioteca_db
PORT=8003
NODE_ENV=development
MS1_URL=http://ms1-usuarios:8001
DIAS_PRESTAMO=15
MAX_RENOVACIONES=2
MULTA_POR_DIA=2.50
```

### package.json

```json
{
  "name": "ms3-biblioteca",
  "version": "1.0.0",
  "scripts": {
    "start": "node app.js",
    "dev": "nodemon app.js",
    "test": "jest",
    "seed": "node seed.js"
  },
  "dependencies": {
    "express": "^4.18.2",
    "mongoose": "^7.5.0",
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "axios": "^1.5.0",
    "express-rate-limit": "^6.10.0"
  }
}
```

## 🌱 Datos de Prueba

El servicio incluye un seeder que genera **25,000+ libros** con datos realistas:

```bash
# Ejecutar seeder
npm run seed
```

### Categorías de Libros

- **Ciencias**: Matemáticas, Física, Química, Biología
- **Ingeniería**: Sistemas, Civil, Industrial, Electrónica
- **Humanidades**: Historia, Filosofía, Literatura, Arte
- **Ciencias Sociales**: Psicología, Sociología, Economía
- **Medicina**: Anatomía, Fisiología, Farmacología
- **Derecho**: Civil, Penal, Constitucional

### Datos Generados

- Títulos realistas por categoría
- Autores conocidos en cada área
- ISBNs válidos
- Editoriales reales
- Años de publicación coherentes

## 🔄 Integración con MS1

Validación de usuarios contra MS1:

```javascript
const axios = require("axios");

const validarUsuario = async (usuarioId) => {
  try {
    const response = await axios.get(
      `${process.env.MS1_URL}/usuarios/${usuarioId}`
    );
    return response.status === 200;
  } catch (error) {
    return false;
  }
};

// Middleware para validar usuario
const validarUsuarioMiddleware = async (req, res, next) => {
  const { usuarioId } = req.body;

  if (!(await validarUsuario(usuarioId))) {
    return res.status(404).json({ error: "Usuario no encontrado" });
  }

  next();
};
```

## 🧪 Testing

```bash
# Ejecutar tests
npm test

# Tests con cobertura
npm run test:coverage

# Tests de integración
npm run test:integration
```

## 📋 Ejemplos de Uso

### Buscar Libros

```bash
# Buscar por título
curl "http://localhost:8003/libros/buscar?titulo=programacion"

# Buscar por autor
curl "http://localhost:8003/libros/buscar?autor=garcia"

# Buscar por categoría
curl "http://localhost:8003/libros/categoria/Ingeniería"

# Solo libros disponibles
curl "http://localhost:8003/libros/disponibles"
```

### Crear Préstamo

```bash
curl -X POST "http://localhost:8003/prestamos" \
     -H "Content-Type: application/json" \
     -d '{
       "usuarioId": 1,
       "libroId": "64f7b8c8e1234567890abcde",
       "fechaDevolucion": "2024-11-20T00:00:00.000Z"
     }'
```

### Devolver Libro

```bash
curl -X POST "http://localhost:8003/prestamos/64f7b8c8e1234567890abcdf/devolver" \
     -H "Content-Type: application/json" \
     -d '{
       "observaciones": "Libro en buen estado"
     }'
```

## 🔍 Búsqueda Avanzada

Sistema de búsqueda con múltiples criterios:

```javascript
router.get("/libros/buscar", async (req, res) => {
  const { titulo, autor, isbn, categoria, anio, disponible } = req.query;

  let filtros = {};

  if (titulo) filtros.titulo = new RegExp(titulo, "i");
  if (autor) filtros.autor = new RegExp(autor, "i");
  if (isbn) filtros.isbn = isbn;
  if (categoria) filtros.categoria = categoria;
  if (anio) filtros.anio = parseInt(anio);
  if (disponible !== undefined) filtros.disponible = disponible === "true";

  try {
    const libros = await Libro.find(filtros).sort({ titulo: 1 }).limit(100);

    res.json(libros);
  } catch (error) {
    res.status(500).json({ error: "Error en búsqueda" });
  }
});
```

## 📊 Sistema de Multas

Calcul automático de multas por retraso:

```javascript
const calcularMulta = (fechaDevolucion, fechaDevolucionReal) => {
  const diasRetraso = Math.ceil(
    (fechaDevolucionReal - fechaDevolucion) / (1000 * 60 * 60 * 24)
  );

  if (diasRetraso <= 0) return 0;

  const multaPorDia = parseFloat(process.env.MULTA_POR_DIA) || 2.5;
  return diasRetraso * multaPorDia;
};

// Aplicar al devolver libro
router.post("/prestamos/:id/devolver", async (req, res) => {
  const prestamo = await Prestamo.findById(req.params.id);
  const fechaDevolucionReal = new Date();

  const monto = calcularMulta(prestamo.fechaDevolucion, fechaDevolucionReal);

  if (monto > 0) {
    await Deuda.create({
      usuarioId: prestamo.usuarioId,
      prestamoId: prestamo._id,
      monto,
      concepto: `Multa por retraso de ${Math.ceil(
        (fechaDevolucionReal - prestamo.fechaDevolucion) / (1000 * 60 * 60 * 24)
      )} días`,
    });
  }

  // Actualizar préstamo...
});
```

## 📈 Reportes y Estadísticas

```javascript
// Libros más prestados
router.get("/estadisticas/top-libros", async (req, res) => {
  const topLibros = await Prestamo.aggregate([
    { $group: { _id: "$libroId", count: { $sum: 1 } } },
    { $sort: { count: -1 } },
    { $limit: 10 },
    {
      $lookup: {
        from: "libros",
        localField: "_id",
        foreignField: "_id",
        as: "libro",
      },
    },
  ]);

  res.json(topLibros);
});

// Estadísticas por categoría
router.get("/estadisticas/categorias", async (req, res) => {
  const stats = await Libro.aggregate([
    {
      $group: {
        _id: "$categoria",
        total: { $sum: 1 },
        disponibles: { $sum: { $cond: ["$disponible", 1, 0] } },
      },
    },
    { $sort: { total: -1 } },
  ]);

  res.json(stats);
});
```

## 🔒 Middleware de Seguridad

```javascript
const rateLimit = require("express-rate-limit");

// Rate limiting
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutos
  max: 100, // máximo 100 requests por IP
  message: "Demasiadas solicitudes, intenta más tarde",
});

app.use("/api/", limiter);

// Validación de entrada
const validarPrestamo = (req, res, next) => {
  const { usuarioId, libroId } = req.body;

  if (!usuarioId || !libroId) {
    return res.status(400).json({ error: "Datos requeridos faltantes" });
  }

  next();
};
```

## 📊 Monitoreo

- **Health Check**: `/health`
- **Stats**: `/stats`
- **Morgan**: Logging de requests HTTP
- **Winston**: Logging estructurado

## 🔧 Mantenimiento

### Backup de MongoDB

```bash
docker exec mongo mongodump --db biblioteca_db --out /backup
```

### Índices de Rendimiento

```javascript
// Crear índices para búsquedas
libroSchema.index({ titulo: "text", autor: "text" });
libroSchema.index({ categoria: 1 });
libroSchema.index({ disponible: 1 });
prestamoSchema.index({ usuarioId: 1 });
prestamoSchema.index({ estado: 1 });
```

### Logs

```bash
docker logs ms3-biblioteca -f
```

---

**Desarrollado para el Sistema de Intranet Universitario**
