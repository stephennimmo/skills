package com.example.customerapi.error;

import jakarta.ws.rs.WebApplicationException;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.ext.ExceptionMapper;
import jakarta.ws.rs.ext.Provider;
import org.jboss.logging.Logger;

import java.util.UUID;

/**
 * Keeps the status of framework errors (400 malformed JSON, 404 unknown path, 405, 415, ...)
 * instead of letting ThrowableMapper turn them into 500s. Client errors are expected: log at
 * debug and return the reason phrase. Server errors are unexpected: log at error with an errorId.
 */
@Provider
public class WebApplicationExceptionMapper implements ExceptionMapper<WebApplicationException> {

    private static final Logger LOG = Logger.getLogger(WebApplicationExceptionMapper.class);

    @Override
    public Response toResponse(WebApplicationException exception) {
        Response.StatusType status = exception.getResponse().getStatusInfo();
        ErrorResponse errorResponse;
        if (status.getFamily() == Response.Status.Family.SERVER_ERROR) {
            String errorId = UUID.randomUUID().toString();
            LOG.errorf(exception, "Unexpected error, errorId=%s", errorId);
            errorResponse = new ErrorResponse(errorId, new ErrorMessage("An unexpected system error has occurred"));
        } else {
            LOG.debug(exception.getMessage());
            errorResponse = new ErrorResponse(new ErrorMessage(status.getReasonPhrase()));
        }
        // fromResponse keeps the original status and headers (for example Allow on a 405).
        return Response.fromResponse(exception.getResponse())
                .type(MediaType.APPLICATION_JSON)
                .entity(errorResponse)
                .build();
    }
}
