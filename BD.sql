CREATE DATABASE negocio_telas;

USE negocio_telas;

CREATE TABLE productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    stock DECIMAL(10,2) NOT NULL,
    precio DECIMAL(10,2) NOT NULL
);

select * from productos;