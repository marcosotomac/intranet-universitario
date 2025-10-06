const express = require("express");
const mongoose = require("mongoose");
const cors = require("cors");
const helmet = require("helmet");
const morgan = require("morgan");
const swaggerJsDoc = require("swagger-jsdoc");
const swaggerUI = require("swagger-ui-express");
require("dotenv").config();

const libroRoutes = require("./routes/libros");
const prestamoRoutes = require("./routes/prestamos");

const app = express();
const PORT = process.env.PORT || 8003;

// Swagger configuration
const swaggerOptions = {
  definition: {
    openapi: "3.0.0",
    info: {
      title: "MS3 - Biblioteca API",
      version: "1.0.0",
      description:
        "Microservicio para gestión de biblioteca del sistema Intranet Universitario",
    },
    servers: [
      {
        url: `http://localhost:${PORT}`,
        description: "Development server",
      },
    ],
  },
  apis: ["./src/routes/*.js", "./src/models/*.js"],
};

const swaggerDocs = swaggerJsDoc(swaggerOptions);

// Middleware
app.use(helmet());
app.use(cors());
app.use(morgan("combined"));
app.use(express.json({ limit: "10mb" }));
app.use(express.urlencoded({ extended: true }));

// Swagger
app.use("/api-docs", swaggerUI.serve, swaggerUI.setup(swaggerDocs));

// Routes
app.get("/health", (req, res) => {
  res.json({
    status: "healthy",
    service: "ms3-biblioteca",
    timestamp: new Date().toISOString(),
  });
});

app.use("/api/v1/libros", libroRoutes);
app.use("/api/v1/prestamos", prestamoRoutes);

// Error handling middleware
app.use((err, req, res, next) => {
  console.error("Error:", err);
  res.status(err.status || 500).json({
    error: {
      message: err.message || "Error interno del servidor",
      status: err.status || 500,
    },
  });
});

// 404 handler
app.use("*", (req, res) => {
  res.status(404).json({
    error: {
      message: "Endpoint no encontrado",
      status: 404,
    },
  });
});

// MongoDB connection
const MONGODB_URI =
  process.env.MONGODB_URI ||
  "mongodb://biblioteca_user:biblioteca_pass@localhost:27017/biblioteca_db?authSource=admin";

mongoose
  .connect(MONGODB_URI, {
    useNewUrlParser: true,
    useUnifiedTopology: true,
  })
  .then(() => {
    console.log("✅ Conectado a MongoDB");

    // Start server
    app.listen(PORT, () => {
      console.log(`🚀 MS3 - Biblioteca ejecutándose en puerto ${PORT}`);
      console.log(
        `📚 Swagger UI disponible en http://localhost:${PORT}/api-docs`
      );
    });
  })
  .catch((err) => {
    console.error("❌ Error conectando a MongoDB:", err);
    process.exit(1);
  });

// Graceful shutdown
process.on("SIGINT", async () => {
  console.log("🛑 Cerrando servidor...");
  await mongoose.connection.close();
  process.exit(0);
});

module.exports = app;
