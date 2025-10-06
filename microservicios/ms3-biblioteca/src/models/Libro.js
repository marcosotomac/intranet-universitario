const mongoose = require("mongoose");

/**
 * @swagger
 * components:
 *   schemas:
 *     Libro:
 *       type: object
 *       required:
 *         - isbn
 *         - titulo
 *         - autores
 *       properties:
 *         isbn:
 *           type: string
 *           description: Código ISBN único del libro
 *         titulo:
 *           type: string
 *           description: Título del libro
 *         autores:
 *           type: array
 *           items:
 *             type: string
 *           description: Lista de autores
 *         editorial:
 *           type: string
 *           description: Editorial del libro
 *         anioPublicacion:
 *           type: number
 *           description: Año de publicación
 *         categoria:
 *           type: string
 *           description: Categoría temática
 *         ubicacion:
 *           type: string
 *           description: Ubicación física en biblioteca
 *         copias:
 *           type: number
 *           description: Número total de copias
 *         copiasDisponibles:
 *           type: number
 *           description: Copias disponibles para préstamo
 *         descripcion:
 *           type: string
 *           description: Descripción del libro
 *         imagen:
 *           type: string
 *           description: URL de imagen de portada
 *         estado:
 *           type: boolean
 *           description: Estado activo/inactivo
 */

const libroSchema = new mongoose.Schema(
  {
    isbn: {
      type: String,
      required: true,
      unique: true,
      trim: true,
      maxlength: 17,
    },
    titulo: {
      type: String,
      required: true,
      trim: true,
      maxlength: 300,
    },
    autores: [
      {
        type: String,
        required: true,
        trim: true,
        maxlength: 100,
      },
    ],
    editorial: {
      type: String,
      trim: true,
      maxlength: 100,
    },
    anioPublicacion: {
      type: Number,
      min: 1000,
      max: new Date().getFullYear() + 1,
    },
    categoria: {
      type: String,
      trim: true,
      maxlength: 50,
      enum: [
        "Ciencias",
        "Ingeniería",
        "Medicina",
        "Derecho",
        "Educación",
        "Economía",
        "Psicología",
        "Historia",
        "Literatura",
        "Filosofía",
        "Arte",
        "Arquitectura",
        "Matemáticas",
        "Física",
        "Química",
        "Biología",
        "Informática",
        "Administración",
        "Comunicaciones",
        "Otro",
      ],
    },
    ubicacion: {
      type: String,
      trim: true,
      maxlength: 20,
    },
    copias: {
      type: Number,
      required: true,
      min: 1,
      default: 1,
    },
    copiasDisponibles: {
      type: Number,
      required: true,
      min: 0,
      default: 1,
    },
    descripcion: {
      type: String,
      trim: true,
      maxlength: 1000,
    },
    imagen: {
      type: String,
      trim: true,
    },
    estado: {
      type: Boolean,
      default: true,
    },
    fechaCreacion: {
      type: Date,
      default: Date.now,
    },
    fechaActualizacion: {
      type: Date,
      default: Date.now,
    },
  },
  {
    timestamps: true,
  }
);

// Indexes for better performance
libroSchema.index({ titulo: "text", autores: "text", categoria: "text" });
libroSchema.index({ categoria: 1 });
libroSchema.index({ estado: 1 });
libroSchema.index({ copiasDisponibles: 1 });

// Update fechaActualizacion on save
libroSchema.pre("save", function (next) {
  this.fechaActualizacion = new Date();
  next();
});

// Validate that copiasDisponibles <= copias
libroSchema.pre("save", function (next) {
  if (this.copiasDisponibles > this.copias) {
    return next(
      new Error("Las copias disponibles no pueden ser mayores al total")
    );
  }
  next();
});

module.exports = mongoose.model("Libro", libroSchema);
