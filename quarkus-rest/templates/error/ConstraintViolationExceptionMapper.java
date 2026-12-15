package com.example.customerapi.error;

import jakarta.validation.ConstraintViolationException;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.ext.ExceptionMapper;
import jakarta.ws.rs.ext.Provider;

import java.util.List;

/**
 * Bean Validation failures are expected errors: return 400 with one message per
 * violation, using the property path as the message path.
 */
@Provider
public class ConstraintViolationExceptionMapper implements ExceptionMapper<ConstraintViolationException> {

    @Override
    public Response toResponse(ConstraintViolationException exception) {
        List<ErrorMessage> errorMessages = exception.getConstraintViolations().stream()
                .map(violation -> new ErrorMessage(violation.getPropertyPath().toString(), violation.getMessage()))
                .toList();
        return Response.status(Response.Status.BAD_REQUEST)
                .type(MediaType.APPLICATION_JSON)
                .entity(new ErrorResponse(errorMessages))
                .build();
    }
}
