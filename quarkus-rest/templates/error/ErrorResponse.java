package com.example.customerapi.error;

import java.util.List;

/**
 * The single error body for every API error.
 * <ul>
 *   <li>Expected errors (4xx): one or more messages, usually with a path, and no errorId.</li>
 *   <li>Unexpected errors (5xx): exactly one generic message and an errorId that is also logged.</li>
 * </ul>
 */
public record ErrorResponse(String errorId, List<ErrorMessage> errorMessages) {

    public ErrorResponse(List<ErrorMessage> errorMessages) {
        this(null, errorMessages);
    }

    public ErrorResponse(String errorId, ErrorMessage errorMessage) {
        this(errorId, List.of(errorMessage));
    }

    public ErrorResponse(ErrorMessage errorMessage) {
        this(null, List.of(errorMessage));
    }
}
