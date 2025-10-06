package com.intranet.cursos.dto;

import jakarta.validation.constraints.NotNull;

public class MatriculaCreateDto {

    @NotNull(message = "El ID de la sección es obligatorio")
    private Long seccionId;

    @NotNull(message = "El ID del estudiante es obligatorio")
    private Long estudianteId;

    @NotNull(message = "El periodo académico es obligatorio")
    private String periodoAcademico;

    // Constructors
    public MatriculaCreateDto() {
    }

    public MatriculaCreateDto(Long seccionId, Long estudianteId, String periodoAcademico) {
        this.seccionId = seccionId;
        this.estudianteId = estudianteId;
        this.periodoAcademico = periodoAcademico;
    }

    // Getters and Setters
    public Long getSeccionId() {
        return seccionId;
    }

    public void setSeccionId(Long seccionId) {
        this.seccionId = seccionId;
    }

    public Long getEstudianteId() {
        return estudianteId;
    }

    public void setEstudianteId(Long estudianteId) {
        this.estudianteId = estudianteId;
    }

    public String getPeriodoAcademico() {
        return periodoAcademico;
    }

    public void setPeriodoAcademico(String periodoAcademico) {
        this.periodoAcademico = periodoAcademico;
    }
}