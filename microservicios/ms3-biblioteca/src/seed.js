const mongoose = require("mongoose");
const faker = require("faker");
const Libro = require("./models/Libro");
require("dotenv").config();

// Set Spanish locale for faker
faker.locale = "es";

const MONGODB_URI =
  process.env.MONGODB_URI ||
  "mongodb://biblioteca_user:biblioteca_pass@localhost:27017/biblioteca_db?authSource=admin";

const categorias = [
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
];

const editoriales = [
  "Pearson",
  "McGraw-Hill",
  "Cengage Learning",
  "Wiley",
  "Springer",
  "Editorial Universitaria",
  "Fondo de Cultura Económica",
  "Alianza Editorial",
  "Paidós",
  "Crítica",
  "Anagrama",
  "Tusquets",
  "Planeta",
];

const ubicaciones = [
  "A1-01",
  "A1-02",
  "A2-01",
  "A2-02",
  "B1-01",
  "B1-02",
  "B2-01",
  "B2-02",
  "C1-01",
  "C1-02",
  "C2-01",
  "C2-02",
  "D1-01",
  "D1-02",
  "D2-01",
  "D2-02",
];

function generarISBN() {
  const prefix = "978";
  const group = faker.random.number({ min: 0, max: 9 });
  const publisher = faker.random.number({ min: 1000, max: 9999 });
  const title = faker.random.number({ min: 100, max: 999 });
  const checkDigit = faker.random.number({ min: 0, max: 9 });

  return `${prefix}-${group}-${publisher}-${title}-${checkDigit}`;
}

function generarLibro() {
  const categoria = faker.random.arrayElement(categorias);
  const copias = faker.random.number({ min: 1, max: 10 });
  const copiasDisponibles = faker.random.number({ min: 0, max: copias });

  return {
    isbn: generarISBN(),
    titulo: faker.lorem.words(faker.random.number({ min: 2, max: 8 })),
    autores: Array.from(
      { length: faker.random.number({ min: 1, max: 3 }) },
      () => `${faker.name.firstName()} ${faker.name.lastName()}`
    ),
    editorial: faker.random.arrayElement(editoriales),
    anioPublicacion: faker.random.number({ min: 1980, max: 2024 }),
    categoria,
    ubicacion: faker.random.arrayElement(ubicaciones),
    copias,
    copiasDisponibles,
    descripcion: faker.lorem.sentences(3),
    imagen: `https://picsum.photos/400/600?random=${faker.random.number({
      min: 1,
      max: 1000,
    })}`,
    estado: true,
  };
}

async function seedLibros() {
  try {
    console.log("🔌 Conectando a MongoDB...");
    await mongoose.connect(MONGODB_URI, {
      useNewUrlParser: true,
      useUnifiedTopology: true,
    });

    console.log("✅ Conectado a MongoDB");

    // Verificar si ya existen libros
    const count = await Libro.countDocuments();
    if (count > 0) {
      console.log(
        `📚 La base de datos ya tiene ${count} libros. Saltando el seeding.`
      );
      return;
    }

    console.log("🌱 Iniciando seeding de libros...");

    const BATCH_SIZE = 1000;
    const TOTAL_LIBROS = 25000; // Datos masivos como requiere el proyecto

    let librosCreados = 0;

    for (let i = 0; i < TOTAL_LIBROS; i += BATCH_SIZE) {
      const batch = [];
      const batchEnd = Math.min(i + BATCH_SIZE, TOTAL_LIBROS);

      for (let j = i; j < batchEnd; j++) {
        try {
          batch.push(generarLibro());
        } catch (error) {
          console.warn(`Error generando libro ${j}:`, error.message);
        }
      }

      try {
        await Libro.insertMany(batch, { ordered: false });
        librosCreados += batch.length;
        console.log(`📖 Creados ${librosCreados}/${TOTAL_LIBROS} libros`);
      } catch (error) {
        if (error.writeErrors) {
          const successCount = batch.length - error.writeErrors.length;
          librosCreados += successCount;
          console.log(
            `⚠️  Batch con algunos errores: ${successCount}/${batch.length} libros creados`
          );
        } else {
          console.error("Error en batch:", error.message);
        }
      }
    }

    console.log("✅ Seeding completado!");
    console.log(`📊 Total de libros creados: ${await Libro.countDocuments()}`);

    // Estadísticas por categoría
    const stats = await Libro.aggregate([
      { $match: { estado: true } },
      { $group: { _id: "$categoria", count: { $sum: 1 } } },
      { $sort: { count: -1 } },
    ]);

    console.log("📈 Estadísticas por categoría:");
    stats.forEach((stat) => {
      console.log(`  ${stat._id}: ${stat.count} libros`);
    });
  } catch (error) {
    console.error("❌ Error en seeding:", error);
  } finally {
    await mongoose.connection.close();
    console.log("🔌 Conexión cerrada");
  }
}

if (require.main === module) {
  seedLibros();
}

module.exports = seedLibros;
