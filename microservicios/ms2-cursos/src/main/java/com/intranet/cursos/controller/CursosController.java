package com.intranet.cursos.controller;

import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.intranet.cursos.dto.CursoCreateDto;
import com.intranet.cursos.dto.MatriculaCreateDto;
import com.intranet.cursos.entity.Curso;
import com.intranet.cursos.entity.Matricula;
import com.intranet.cursos.repository.CursoRepository;
import com.intranet.cursos.repository.MatriculaRepository;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;

@RestController
@RequestMapping("/api/v1")
@Tag(name = "Cursos y Matrículas", description = "API para gestión de cursos y matrículas")
public class CursosController {

    @Autowired
    private CursoRepository cursoRepository;

    @Autowired
    private MatriculaRepository matriculaRepository;

    @GetMapping("/health")
    @Operation(summary = "Health check", description = "Verificar estado del servicio")
    public ResponseEntity<Map<String, String>> healthCheck() {
        return ResponseEntity.ok(Map.of(
                "status", "healthy",
                "service", "ms2-cursos"));
    }

    // CRUD Cursos
    @PostMapping("/cursos")
    @Operation(summary = "Crear curso", description = "Crear un nuevo curso")
    public ResponseEntity<Curso> createCurso(@Valid @RequestBody CursoCreateDto cursoDto) {
        Curso curso = new Curso(
                cursoDto.getCodigo(),
                cursoDto.getNombre(),
                cursoDto.getDescripcion(),
                cursoDto.getCreditos(),
                cursoDto.getHorasTeoricas(),
                cursoDto.getHorasPracticas(),
                cursoDto.getFacultad(),
                cursoDto.getEscuela());

        Curso savedCurso = cursoRepository.save(curso);
        return ResponseEntity.status(HttpStatus.CREATED).body(savedCurso);
    }

    @GetMapping("/cursos")
    @Operation(summary = "Listar cursos", description = "Obtener lista de cursos activos")
    public ResponseEntity<Page<Curso>> getCursos(
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size) {
        Page<Curso> cursos = cursoRepository.findByEstadoTrue(PageRequest.of(page, size));
        return ResponseEntity.ok(cursos);
    }

    @GetMapping("/cursos/{id}")
    @Operation(summary = "Obtener curso", description = "Obtener curso por ID")
    public ResponseEntity<Curso> getCurso(@PathVariable Long id) {
        return cursoRepository.findById(id)
                .filter(curso -> curso.getEstado())
                .map(curso -> ResponseEntity.ok(curso))
                .orElse(ResponseEntity.notFound().build());
    }

    @GetMapping("/cursos/codigo/{codigo}")
    @Operation(summary = "Obtener curso por código", description = "Buscar curso por código")
    public ResponseEntity<Curso> getCursoByCodigo(@PathVariable String codigo) {
        return cursoRepository.findByCodigoAndEstadoTrue(codigo)
                .map(curso -> ResponseEntity.ok(curso))
                .orElse(ResponseEntity.notFound().build());
    }

    @GetMapping("/cursos/facultad/{facultad}")
    @Operation(summary = "Cursos por facultad", description = "Obtener cursos de una facultad")
    public ResponseEntity<List<Curso>> getCursosByFacultad(@PathVariable String facultad) {
        List<Curso> cursos = cursoRepository.findByFacultadAndEstadoTrue(facultad);
        return ResponseEntity.ok(cursos);
    }

    // CRUD Matrículas
    @PostMapping("/matriculas")
    @Operation(summary = "Crear matrícula", description = "Matricular estudiante en sección")
    public ResponseEntity<Map<String, String>> createMatricula(@Valid @RequestBody MatriculaCreateDto matriculaDto) {
        // Validar que el estudiante existe (llamada a MS1)
        // TODO: Implementar validación con MS1

        // Validar que la sección existe y tiene cupo
        // TODO: Implementar validación de cupo

        // Crear matrícula
        Matricula matricula = new Matricula();
        matricula.setEstudianteId(matriculaDto.getEstudianteId());
        matricula.setPeriodoAcademico(matriculaDto.getPeriodoAcademico());

        // TODO: Setear sección cuando se implemente el repositorio completo

        return ResponseEntity.status(HttpStatus.CREATED)
                .body(Map.of("message", "Matrícula creada exitosamente"));
    }

    @GetMapping("/matriculas/estudiante/{estudianteId}")
    @Operation(summary = "Matrículas de estudiante", description = "Obtener matrículas de un estudiante")
    public ResponseEntity<List<Matricula>> getMatriculasByEstudiante(@PathVariable Long estudianteId) {
        List<Matricula> matriculas = matriculaRepository.findByEstudianteIdAndEstadoTrue(estudianteId);
        return ResponseEntity.ok(matriculas);
    }

    @GetMapping("/matriculas/periodo/{periodo}")
    @Operation(summary = "Matrículas por periodo", description = "Obtener matrículas de un periodo académico")
    public ResponseEntity<List<Matricula>> getMatriculasByPeriodo(@PathVariable String periodo) {
        List<Matricula> matriculas = matriculaRepository.findByPeriodoAcademicoAndEstadoTrue(periodo);
        return ResponseEntity.ok(matriculas);
    }
}