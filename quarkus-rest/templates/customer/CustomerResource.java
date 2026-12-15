package com.example.customerapi.customer;

import com.example.customerapi.error.ErrorResponse;
import com.example.customerapi.security.Roles;
import jakarta.annotation.security.RolesAllowed;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.DELETE;
import jakarta.ws.rs.DefaultValue;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.PUT;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.Context;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.core.UriInfo;
import org.eclipse.microprofile.openapi.annotations.enums.SchemaType;
import org.eclipse.microprofile.openapi.annotations.media.Content;
import org.eclipse.microprofile.openapi.annotations.media.Schema;
import org.eclipse.microprofile.openapi.annotations.responses.APIResponse;

import java.net.URI;
import java.util.List;

@Path("/api/v1/customers")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
public class CustomerResource {

    private final CustomerService customerService;

    public CustomerResource(CustomerService customerService) {
        this.customerService = customerService;
    }

    @GET
    @RolesAllowed(Roles.CRM_READ)
    @APIResponse(responseCode = "200", content = @Content(schema = @Schema(implementation = CustomerResponse.class, type = SchemaType.ARRAY)))
    @APIResponse(responseCode = "400", description = "Invalid paging parameters", content = @Content(schema = @Schema(implementation = ErrorResponse.class)))
    public Response list(@QueryParam("pageIndex") @DefaultValue("0") @Min(0) int pageIndex,
                         @QueryParam("pageSize") @DefaultValue("20") @Min(1) @Max(100) int pageSize) {
        List<CustomerResponse> customers = customerService.findAll(pageIndex, pageSize).stream()
                .map(CustomerResponse::from)
                .toList();
        return Response.ok(customers).build();
    }

    @GET
    @Path("/{customerId}")
    @RolesAllowed(Roles.CRM_READ)
    @APIResponse(responseCode = "200", content = @Content(schema = @Schema(implementation = CustomerResponse.class)))
    @APIResponse(responseCode = "404", description = "Customer not found")
    public Response get(@PathParam("customerId") Integer customerId) {
        return customerService.findById(customerId)
                .map(customer -> Response.ok(CustomerResponse.from(customer)).build())
                .orElseGet(() -> Response.status(Response.Status.NOT_FOUND).build());
    }

    @POST
    @RolesAllowed(Roles.CRM_WRITE)
    @APIResponse(responseCode = "201", content = @Content(schema = @Schema(implementation = CustomerResponse.class)))
    @APIResponse(responseCode = "400", description = "Invalid request", content = @Content(schema = @Schema(implementation = ErrorResponse.class)))
    public Response create(@Valid NewCustomerRequest request, @Context UriInfo uriInfo) {
        Customer customer = customerService.create(request.toDomain());
        URI location = uriInfo.getAbsolutePathBuilder().path(customer.customerId().toString()).build();
        return Response.created(location).entity(CustomerResponse.from(customer)).build();
    }

    @PUT
    @Path("/{customerId}")
    @RolesAllowed(Roles.CRM_WRITE)
    @APIResponse(responseCode = "200", content = @Content(schema = @Schema(implementation = CustomerResponse.class)))
    @APIResponse(responseCode = "400", description = "Invalid request", content = @Content(schema = @Schema(implementation = ErrorResponse.class)))
    @APIResponse(responseCode = "404", description = "Customer not found")
    public Response update(@PathParam("customerId") Integer customerId, @Valid EditCustomerRequest request) {
        return customerService.update(request.toDomain(customerId))
                .map(customer -> Response.ok(CustomerResponse.from(customer)).build())
                .orElseGet(() -> Response.status(Response.Status.NOT_FOUND).build());
    }

    @DELETE
    @Path("/{customerId}")
    @RolesAllowed(Roles.CRM_WRITE)
    @APIResponse(responseCode = "204", description = "Customer deleted")
    @APIResponse(responseCode = "404", description = "Customer not found")
    public Response delete(@PathParam("customerId") Integer customerId) {
        return customerService.delete(customerId)
                ? Response.noContent().build()
                : Response.status(Response.Status.NOT_FOUND).build();
    }
}
