package com.example.customerapi.customer;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;

public record EditCustomerRequest(
        @NotBlank(message = "{customer.name.required}") String name,
        @NotBlank(message = "{customer.email.required}") @Email(message = "{customer.email.invalid}") String email) {

    public Customer toDomain(Integer customerId) {
        return new Customer(customerId, name, email);
    }
}
