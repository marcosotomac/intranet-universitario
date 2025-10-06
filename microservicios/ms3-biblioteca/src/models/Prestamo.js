const mongoose = require("mongoose");

/**
 * @swagger
 * components:
 *   schemas:
 *     Prestamo:
 *       type: object
 *       required:
 *         - libroId
 *         - usuarioId
 *         - fechaPrestamo
 *         - fechaVencimiento
 *       properties:
 *         libroId:
 *           type: string
 *           description: ID del libro prestado
 *         usuarioId:
 *           type: number
 *           description: ID del usuario (referencia a MS1)
 *         fechaPrestamo:
 *           type: string
 *           format: date-time
 *           description: Fecha del préstamo
 *         fechaVencimiento:
 *           type: string
 *           format: date-time
 *           description: Fecha de vencimiento
 *         fechaDevolucion:
 *           type: string
 *           format: date-time
 *           description: Fecha de devolución
 *         estado:
 *           type: string
 *           enum: [ACTIVO, DEVUELTO, VENCIDO, RENOVADO]
 *           description: Estado del préstamo
 *         renovaciones:
 *           type: number
 *           description: Número de renovaciones
 *         observaciones:
 *           type: string
 *           description: Observaciones del préstamo
 */

const prestamoSchema = new mongoose.Schema(
  {
    libroId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: "Libro",
      required: true,
    },
    usuarioId: {
      type: Number,
      required: true,
      index: true,
    },
    fechaPrestamo: {
      type: Date,
      required: true,
      default: Date.now,
    },
    fechaVencimiento: {
      type: Date,
      required: true,
    },
    fechaDevolucion: {
      type: Date,
    },
    estado: {
      type: String,
      enum: ["ACTIVO", "DEVUELTO", "VENCIDO", "RENOVADO"],
      default: "ACTIVO",
      required: true,
    },
    renovaciones: {
      type: Number,
      default: 0,
      min: 0,
      max: 3,
    },
    observaciones: {
      type: String,
      maxlength: 500,
    },
    multaMonto: {
      type: Number,
      default: 0,
      min: 0,
    },
    fechaCreacion: {
      type: Date,
      default: Date.now,
    },
  },
  {
    timestamps: true,
  }
);

// Indexes
prestamoSchema.index({ usuarioId: 1, estado: 1 });
prestamoSchema.index({ fechaVencimiento: 1, estado: 1 });
prestamoSchema.index({ libroId: 1 });

// Calculate multa before save
prestamoSchema.pre("save", function (next) {
  if (this.estado === "VENCIDO" && !this.fechaDevolucion) {
    const diasVencidos = Math.floor(
      (Date.now() - this.fechaVencimiento) / (1000 * 60 * 60 * 24)
    );
    if (diasVencidos > 0) {
      this.multaMonto = diasVencidos * 1.0; // S/. 1.00 por día
    }
  }
  next();
});

module.exports = mongoose.model("Prestamo", prestamoSchema);
