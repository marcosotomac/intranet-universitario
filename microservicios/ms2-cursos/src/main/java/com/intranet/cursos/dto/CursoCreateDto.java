package com.intranet.cursos.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

public class CursoCreateDto {

    @NotBlank(message = "El código del curso es obligatorio")
    private String codigo;

    @NotBlank(message = "El nombre del curso es obligatorio")
    private String nombre;

    private String descripcion;

    @NotNull(message = "Los créditos son obligatorios")
    private Integer creditos;

    @NotNull(message = "Las horas teóricas son obligatorias")
    private Integer horasTeoricas;

    @NotNull(message = "Las horas prácticas son obligatorias")
    private Integer horasPracticas;

    private String facultad;
    private String escuela;

    // Constructors
    public CursoCreateDto() {
    }

    public CursoCreateDto(String codigo, String nombre, String descripcion, Integer creditos,
            Integer horasTeoricas, Integer horasPracticas, String facultad, String escuela) {
        this.codigo = codigo;
        this.nombre = nombre;
        this.descripcion = descripcion;
        this.creditos = creditos;
        this.horasTeoricas = horasTeoricas;
        this.horasPracticas = horasPracticas;
        this.facultad = facultad;
        this.escuela = escuela;
    }

    // Getters and Setters
    public String getCodigo() {
        return codigo;
    }

    public void setCodigo(String codigo) {
        this.codigo = codigo;
    }

    public String getNombre() {
        return nombre;
    }

    public void setNombre(String nombre) {
        this.nombre = nombre;
    }

    public String getDescripcion() {
        return descripcion;
    }

    public void setDescripcion(String descripcion) {
        this.descripcion = descripcion;
    }

    public Integer getCreditos() {
        return creditos;
    }

    public void setCreditos(Integer creditos) {
        this.creditos = creditos;
    }

    public Integer getHorasTeoricas() {
        return horasTeoricas;
    }

    public void setHorasTeoricas(Integer horasTeoricas) {
        this.horasTeoricas = horasTeoricas;
    }

    public Integer getHorasPracticas() {
        return horasPracticas;
    }

    public void setHorasPracticas(Integer horasPracticas) {
        this.horasPracticas = horasPracticas;
    }

    public String getFacultad() {
        return facultad;
    }

    public void setFacultad(String facultad) {
        this.facultad = facultad;
    }

    public String getEscuela() {
        return escuela;
    }

    public void setEscuela(String escuela) {
        this.escuela = escuela;
    }
}