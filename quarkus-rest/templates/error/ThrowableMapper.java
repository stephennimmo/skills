package com.example.customerapi.error;

import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.ext.ExceptionMapper;
import jakarta.ws.rs.ext.Provider;
import org.jboss.logging.Logger;

import java.util.UUID;

/**
 * Catch-all for unexpected errors: logs the full exception under a new errorId and
 * returns a generic 500 so no internal details leak to the client.
 */
@Provider
public class ThrowableMapper implements ExceptionMapper<Throwable> {

    private static final Logger LOG = Logger.getLogger(ThrowableMapper.class);

    @Override
    public Response toResponse(Throwable throwable) {
        String errorId = UUID.randomUUID().toString();
        LOG.errorf(throwable, "Unexpected error, errorId=%s", errorId);
        ErrorResponse errorResponse = new ErrorResponse(errorId, new ErrorMessage("An unexpected system error has occurred"));
        return Response.serverError().type(MediaType.APPLICATION_JSON).entity(errorResponse).build();
    }
}
