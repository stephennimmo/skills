package com.example.customerapi.customer;

public record CustomerResponse(Integer customerId, String name, String email) {

    public static CustomerResponse from(Customer customer) {
        return new CustomerResponse(customer.customerId(), customer.name(), customer.email());
    }
}
