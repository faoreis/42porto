#include "codexion.h"

#include "codexion.h"

static int	ft_error(char *message)
{
	fprintf(stderr, "Error: %s\n", message);
	return (1);
}

int	main(int argc, char **argv)
{
	t_sim	sim;

	if (argc != 9)
		return (ft_error("wrong number of arguments"));
	if (!ft_validate_args(argv) || !ft_init_params(argv, &sim.params))
		return (ft_error("invalid arguments"));
	if (!ft_init_sim(&sim))
		return (ft_error("initialization failed"));
	ft_destroy_sim(&sim);
	return (0);
}

// int main(int argc, char **argv)
// {
//     t_params params;

//     if (argc != 9)
//         return (1);

//     if (ft_validate_args(argv) == 0 || ft_init_params(argv, &params) == 0)
//         return (1);

//     return (0);
// }