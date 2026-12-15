package com.example.customerapi.customer;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.transaction.Transactional;

import java.util.List;
import java.util.Optional;

@ApplicationScoped
public class CustomerService {

    private final CustomerRepository customerRepository;

    public CustomerService(CustomerRepository customerRepository) {
        this.customerRepository = customerRepository;
    }

    public List<Customer> findAll(int pageIndex, int pageSize) {
        return customerRepository.findAll().page(pageIndex, pageSize).list().stream()
                .map(CustomerService::toDomain)
                .toList();
    }

    public Optional<Customer> findById(Integer customerId) {
        return customerRepository.findByIdOptional(customerId).map(CustomerService::toDomain);
    }

    @Transactional
    public Customer create(Customer customer) {
        CustomerEntity entity = new CustomerEntity();
        entity.name = customer.name();
        entity.email = customer.email();
        customerRepository.persist(entity);
        return toDomain(entity);
    }

    @Transactional
    public Optional<Customer> update(Customer customer) {
        return customerRepository.findByIdOptional(customer.customerId()).map(entity -> {
            entity.name = customer.name();
            entity.email = customer.email();
            return toDomain(entity);
        });
    }

    @Transactional
    public boolean delete(Integer customerId) {
        return customerRepository.deleteById(customerId);
    }

    private static Customer toDomain(CustomerEntity entity) {
        return new Customer(entity.customerId, entity.name, entity.email);
    }
}
