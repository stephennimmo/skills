package com.example.customerapi.error;

/**
 * One error in an {@link ErrorResponse}. {@code path} names the offending field
 * (for example {@code create.request.name}) and is null when the error is not
 * tied to a field.
 */
public record ErrorMessage(String path, String message) {

    public ErrorMessage(String message) {
        this(null, message);
    }
}
