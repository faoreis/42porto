#include "codexion.h"

int main(int argc, char **argv)
{
    if (argc != 9)
    {
        printf(stderr, "Error: wrong number of arguments\n");
        return (1);
    }

    if (ft_validate_args(argv) == 0)
        return (1);

    return (0);
}