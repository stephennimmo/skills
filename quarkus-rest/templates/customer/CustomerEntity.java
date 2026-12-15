package com.example.customerapi.customer;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.validation.constraints.NotBlank;

import java.util.Objects;

@Entity(name = "Customer")
@Table(name = "customer")
public class CustomerEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "customer_id", nullable = false)
    public Integer customerId;

    @NotBlank(message = "{customer.name.required}")
    @Column(name = "name", nullable = false)
    public String name;

    @NotBlank(message = "{customer.email.required}")
    @Column(name = "email", nullable = false)
    public String email;

    @Override
    public boolean equals(Object o) {
        return o instanceof CustomerEntity other && customerId != null && customerId.equals(other.customerId);
    }

    @Override
    public int hashCode() {
        return getClass().hashCode();
    }

    @Override
    public String toString() {
        return "CustomerEntity{customerId=" + customerId + ", name='" + name + "', email='" + email + "'}";
    }
}
