package com.intranet.cursos.repository;

import java.util.List;
import java.util.Optional;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import com.intranet.cursos.entity.Curso;

@Repository
public interface CursoRepository extends JpaRepository<Curso, Long> {

    Optional<Curso> findByCodigoAndEstadoTrue(String codigo);

    List<Curso> findByEstadoTrue();

    Page<Curso> findByEstadoTrue(Pageable pageable);

    List<Curso> findByFacultadAndEstadoTrue(String facultad);

    List<Curso> findByEscuelaAndEstadoTrue(String escuela);

    @Query("SELECT c FROM Curso c WHERE c.estado = true AND " +
            "(LOWER(c.nombre) LIKE LOWER(CONCAT('%', :term, '%')) OR " +
            "LOWER(c.codigo) LIKE LOWER(CONCAT('%', :term, '%')))")
    List<Curso> searchByNombreOrCodigo(@Param("term") String term);

    @Query("SELECT c FROM Curso c WHERE c.estado = true AND c.creditos = :creditos")
    List<Curso> findByCreditos(@Param("creditos") Integer creditos);
}