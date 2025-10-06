package com.intranet.cursos.repository;

import java.util.List;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import com.intranet.cursos.entity.Matricula;

@Repository
public interface MatriculaRepository extends JpaRepository<Matricula, Long> {

    List<Matricula> findByEstudianteIdAndEstadoTrue(Long estudianteId);

    List<Matricula> findBySeccionIdAndEstadoTrue(Long seccionId);

    Optional<Matricula> findByEstudianteIdAndSeccionIdAndEstadoTrue(Long estudianteId, Long seccionId);

    List<Matricula> findByPeriodoAcademicoAndEstadoTrue(String periodoAcademico);

    List<Matricula> findByEstudianteIdAndPeriodoAcademicoAndEstadoTrue(Long estudianteId, String periodoAcademico);

    @Query("SELECT m FROM Matricula m JOIN m.seccion s JOIN s.curso c " +
            "WHERE m.estudianteId = :estudianteId AND c.facultad = :facultad AND m.estado = true")
    List<Matricula> findByEstudianteIdAndFacultad(@Param("estudianteId") Long estudianteId,
            @Param("facultad") String facultad);

    @Query("SELECT COUNT(m) FROM Matricula m WHERE m.seccion.id = :seccionId AND m.estado = true")
    Long countMatriculasBySeccionId(@Param("seccionId") Long seccionId);

    @Query("SELECT m FROM Matricula m JOIN m.seccion s JOIN s.curso c " +
            "WHERE m.estadoAprobacion = :estadoAprobacion AND c.id = :cursoId AND m.estado = true")
    List<Matricula> findByEstadoAprobacionAndCursoId(@Param("estadoAprobacion") String estadoAprobacion,
            @Param("cursoId") Long cursoId);
}