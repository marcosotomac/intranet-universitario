const express = require("express");
const router = express.Router();
const Libro = require("../models/Libro");
const Joi = require("joi");

// Validation schemas
const libroCreateSchema = Joi.object({
  isbn: Joi.string().required().max(17),
  titulo: Joi.string().required().max(300),
  autores: Joi.array().items(Joi.string().max(100)).min(1).required(),
  editorial: Joi.string().max(100),
  anioPublicacion: Joi.number()
    .integer()
    .min(1000)
    .max(new Date().getFullYear() + 1),
  categoria: Joi.string().valid(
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
    "Otro"
  ),
  ubicacion: Joi.string().max(20),
  copias: Joi.number().integer().min(1).default(1),
  copiasDisponibles: Joi.number().integer().min(0).default(1),
  descripcion: Joi.string().max(1000),
  imagen: Joi.string().uri(),
});

/**
 * @swagger
 * /api/v1/libros:
 *   post:
 *     summary: Crear un nuevo libro
 *     tags: [Libros]
 *     requestBody:
 *       required: true
 *       content:
 *         application/json:
 *           schema:
 *             $ref: '#/components/schemas/Libro'
 *     responses:
 *       201:
 *         description: Libro creado exitosamente
 *       400:
 *         description: Error de validación
 */
router.post("/", async (req, res) => {
  try {
    const { error, value } = libroCreateSchema.validate(req.body);
    if (error) {
      return res.status(400).json({ error: error.details[0].message });
    }

    const libro = new Libro(value);
    await libro.save();

    res.status(201).json(libro);
  } catch (err) {
    if (err.code === 11000) {
      return res.status(400).json({ error: "ISBN ya existe" });
    }
    res.status(500).json({ error: err.message });
  }
});

/**
 * @swagger
 * /api/v1/libros:
 *   get:
 *     summary: Obtener lista de libros
 *     tags: [Libros]
 *     parameters:
 *       - in: query
 *         name: page
 *         schema:
 *           type: integer
 *           default: 1
 *         description: Página
 *       - in: query
 *         name: limit
 *         schema:
 *           type: integer
 *           default: 20
 *         description: Libros por página
 *       - in: query
 *         name: categoria
 *         schema:
 *           type: string
 *         description: Filtrar por categoría
 *       - in: query
 *         name: disponible
 *         schema:
 *           type: boolean
 *         description: Solo libros disponibles
 *     responses:
 *       200:
 *         description: Lista de libros
 */
router.get("/", async (req, res) => {
  try {
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 20;
    const skip = (page - 1) * limit;

    let filter = { estado: true };

    if (req.query.categoria) {
      filter.categoria = req.query.categoria;
    }

    if (req.query.disponible === "true") {
      filter.copiasDisponibles = { $gt: 0 };
    }

    const libros = await Libro.find(filter)
      .sort({ fechaCreacion: -1 })
      .skip(skip)
      .limit(limit);

    const total = await Libro.countDocuments(filter);

    res.json({
      libros,
      pagination: {
        page,
        limit,
        total,
        pages: Math.ceil(total / limit),
      },
    });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

/**
 * @swagger
 * /api/v1/libros/{id}:
 *   get:
 *     summary: Obtener libro por ID
 *     tags: [Libros]
 *     parameters:
 *       - in: path
 *         name: id
 *         required: true
 *         schema:
 *           type: string
 *     responses:
 *       200:
 *         description: Datos del libro
 *       404:
 *         description: Libro no encontrado
 */
router.get("/:id", async (req, res) => {
  try {
    const libro = await Libro.findOne({ _id: req.params.id, estado: true });
    if (!libro) {
      return res.status(404).json({ error: "Libro no encontrado" });
    }
    res.json(libro);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

/**
 * @swagger
 * /api/v1/libros/search:
 *   get:
 *     summary: Buscar libros por texto
 *     tags: [Libros]
 *     parameters:
 *       - in: query
 *         name: q
 *         required: true
 *         schema:
 *           type: string
 *         description: Término de búsqueda
 *     responses:
 *       200:
 *         description: Resultados de búsqueda
 */
router.get("/search", async (req, res) => {
  try {
    const { q } = req.query;
    if (!q) {
      return res.status(400).json({ error: "Parámetro de búsqueda requerido" });
    }

    const libros = await Libro.find({
      $and: [
        { estado: true },
        {
          $or: [
            { titulo: { $regex: q, $options: "i" } },
            { autores: { $regex: q, $options: "i" } },
            { isbn: { $regex: q, $options: "i" } },
            { categoria: { $regex: q, $options: "i" } },
          ],
        },
      ],
    }).limit(50);

    res.json(libros);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

/**
 * @swagger
 * /api/v1/libros/top-prestados:
 *   get:
 *     summary: Obtener libros más prestados
 *     tags: [Libros]
 *     responses:
 *       200:
 *         description: Top libros más prestados
 */
router.get("/top-prestados", async (req, res) => {
  try {
    // Esta consulta será implementada cuando se tenga la relación con préstamos
    const libros = await Libro.find({ estado: true })
      .sort({ fechaCreacion: -1 })
      .limit(10);

    res.json(libros);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

module.exports = router;
