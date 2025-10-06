const express = require("express");
const router = express.Router();
const Prestamo = require("../models/Prestamo");
const Libro = require("../models/Libro");
const Joi = require("joi");

// Validation schemas
const prestamoCreateSchema = Joi.object({
  libroId: Joi.string().required(),
  usuarioId: Joi.number().integer().required(),
  diasPrestamo: Joi.number().integer().min(1).max(30).default(15),
});

/**
 * @swagger
 * /api/v1/prestamos:
 *   post:
 *     summary: Crear un nuevo préstamo
 *     tags: [Prestamos]
 *     requestBody:
 *       required: true
 *       content:
 *         application/json:
 *           schema:
 *             type: object
 *             properties:
 *               libroId:
 *                 type: string
 *               usuarioId:
 *                 type: number
 *               diasPrestamo:
 *                 type: number
 *                 default: 15
 *     responses:
 *       201:
 *         description: Préstamo creado exitosamente
 *       400:
 *         description: Error de validación
 */
router.post("/", async (req, res) => {
  try {
    const { error, value } = prestamoCreateSchema.validate(req.body);
    if (error) {
      return res.status(400).json({ error: error.details[0].message });
    }

    // Verificar que el libro existe y tiene copias disponibles
    const libro = await Libro.findById(value.libroId);
    if (!libro || !libro.estado) {
      return res.status(404).json({ error: "Libro no encontrado" });
    }

    if (libro.copiasDisponibles <= 0) {
      return res.status(400).json({ error: "No hay copias disponibles" });
    }

    // Verificar que el usuario no tenga préstamos vencidos
    const prestamosVencidos = await Prestamo.countDocuments({
      usuarioId: value.usuarioId,
      estado: "VENCIDO",
    });

    if (prestamosVencidos > 0) {
      return res
        .status(400)
        .json({ error: "Usuario tiene préstamos vencidos" });
    }

    // Calcular fecha de vencimiento
    const fechaVencimiento = new Date();
    fechaVencimiento.setDate(fechaVencimiento.getDate() + value.diasPrestamo);

    // Crear préstamo
    const prestamo = new Prestamo({
      libroId: value.libroId,
      usuarioId: value.usuarioId,
      fechaVencimiento,
    });

    await prestamo.save();

    // Actualizar copias disponibles del libro
    libro.copiasDisponibles -= 1;
    await libro.save();

    res.status(201).json(prestamo);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

/**
 * @swagger
 * /api/v1/prestamos/usuario/{usuarioId}:
 *   get:
 *     summary: Obtener préstamos de un usuario
 *     tags: [Prestamos]
 *     parameters:
 *       - in: path
 *         name: usuarioId
 *         required: true
 *         schema:
 *           type: number
 *     responses:
 *       200:
 *         description: Lista de préstamos del usuario
 */
router.get("/usuario/:usuarioId", async (req, res) => {
  try {
    const prestamos = await Prestamo.find({
      usuarioId: parseInt(req.params.usuarioId),
    })
      .populate("libroId", "titulo autores isbn categoria")
      .sort({ fechaCreacion: -1 });

    res.json(prestamos);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

/**
 * @swagger
 * /api/v1/prestamos/{id}/devolver:
 *   put:
 *     summary: Devolver un libro
 *     tags: [Prestamos]
 *     parameters:
 *       - in: path
 *         name: id
 *         required: true
 *         schema:
 *           type: string
 *     requestBody:
 *       content:
 *         application/json:
 *           schema:
 *             type: object
 *             properties:
 *               observaciones:
 *                 type: string
 *     responses:
 *       200:
 *         description: Libro devuelto exitosamente
 *       404:
 *         description: Préstamo no encontrado
 */
router.put("/:id/devolver", async (req, res) => {
  try {
    const prestamo = await Prestamo.findById(req.params.id);
    if (!prestamo) {
      return res.status(404).json({ error: "Préstamo no encontrado" });
    }

    if (prestamo.estado === "DEVUELTO") {
      return res.status(400).json({ error: "Libro ya fue devuelto" });
    }

    // Actualizar préstamo
    prestamo.estado = "DEVUELTO";
    prestamo.fechaDevolucion = new Date();
    if (req.body.observaciones) {
      prestamo.observaciones = req.body.observaciones;
    }

    await prestamo.save();

    // Actualizar copias disponibles del libro
    const libro = await Libro.findById(prestamo.libroId);
    if (libro) {
      libro.copiasDisponibles += 1;
      await libro.save();
    }

    res.json({ message: "Libro devuelto exitosamente", prestamo });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

/**
 * @swagger
 * /api/v1/prestamos/vencidos:
 *   get:
 *     summary: Obtener préstamos vencidos
 *     tags: [Prestamos]
 *     responses:
 *       200:
 *         description: Lista de préstamos vencidos
 */
router.get("/vencidos", async (req, res) => {
  try {
    const prestamos = await Prestamo.find({
      fechaVencimiento: { $lt: new Date() },
      estado: { $in: ["ACTIVO", "RENOVADO"] },
    })
      .populate("libroId", "titulo autores isbn")
      .sort({ fechaVencimiento: 1 });

    res.json(prestamos);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

module.exports = router;
